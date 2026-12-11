"""Workers: one fresh headless Claude Code session per call.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Protocol

from .config import RunConfig
from .harness import HarnessAdapter
from .stage_io import parse_outputs
from .types import Stage, StageOutput, Usage, Workspace


class Worker(Protocol):
    def run(self, ws: Workspace, stage: Stage, attempt: int, prompt: str,
            artifact_dir: Path, prompt_hash: str, *, resume: str | None = None,
            sub: str | None = None, timeout_s: int | None = None) -> StageOutput:
        """Run one session. Must copy the worker's stage workspace to artifact_dir and
        return parsed outputs. Never raises for agent-side failures: set worker_error.
        resume: Claude Code session id to continue; sub: /p2o/work/<sub> (default
        "<stage>/<attempt>"); timeout_s: overrides the stage/run timeout."""


def _to_usage(u: dict) -> Usage:
    return Usage(
        tokens_in=int(u.get("input_tokens", 0) or 0) + int(u.get("cache_creation_input_tokens", 0) or 0),
        tokens_cached=int(u.get("cache_read_input_tokens", 0) or 0),
        tokens_out=int(u.get("output_tokens", 0) or 0),
    )


def parse_stream(stdout: str) -> tuple[Usage, dict | None, str | None]:
    """Parse `claude -p --output-format stream-json --verbose` output (Claude Code 2.1.x, as launched
    by the official harness). Returns (usage, result_event, cap_reason).

    Usage, in order: (1) the sum over requests of raw `stream_event` message_start/message_delta usage
    (--include-partial-messages; per field max within a request). Exact, and covers turns after a kill.
    (2) Only for streams recorded without partial messages: the LAST `result` event's `modelUsage`
    (cumulative over the session). It double-counts input tokens via OpenRouter, which repeats
    input_tokens in message_start and message_delta (dev pilot: 246,558 vs 138,773 input; cached and
    output equal), so it is an upper bound. Never `result.usage`: a session emits one `result` per turn
    (background tasks trigger extra turns) and each covers only its own turn.
    (3) `assistant` usages de-duplicated by message id (zeros via OpenRouter).
    This function (with harness.StreamUsage) is the only place that knows these fields."""
    from .harness import StreamUsage
    per_msg: dict[str, dict] = {}
    meter = StreamUsage()
    result, cap = None, None
    for i, line in enumerate(stdout.splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = d.get("type")
        if t == "stream_event":
            meter.feed(line)
        elif t == "assistant":
            msg = d.get("message") or {}
            if msg.get("usage"):
                per_msg[msg.get("id") or f"_{i}"] = msg["usage"]
        elif t == "result":
            result = d
        elif t == "p2o_cap":
            cap = d.get("reason")
    if meter.requests:            # exact per-request counts (also covers turns after a kill)
        return _to_usage(meter.summed()), result, cap
    if result is not None and result.get("modelUsage"):
        return _model_usage(result["modelUsage"]), result, cap
    total = Usage()
    for u in per_msg.values():
        total = total + _to_usage(u)
    return total, result, cap


def _model_usage(mu: dict) -> Usage:
    """`modelUsage` of a result event: cumulative over the whole session, per model."""
    total = Usage()
    for v in mu.values():
        total = total + Usage(
            tokens_in=int(v.get("inputTokens", 0) or 0) + int(v.get("cacheCreationInputTokens", 0) or 0),
            tokens_cached=int(v.get("cacheReadInputTokens", 0) or 0),
            tokens_out=int(v.get("outputTokens", 0) or 0))
    return total


def parse_usage(stdout: str) -> Usage:
    return parse_stream(stdout)[0]


def session_id_of(stdout: str) -> str | None:
    """`session_id` of the first stream-json event carrying one (the `system`/`init` event)."""
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{") or '"session_id"' not in line:
            continue
        try:
            sid = json.loads(line).get("session_id")
        except (json.JSONDecodeError, AttributeError):
            continue
        if sid:
            return str(sid)
    return None


API_KEY_ENV = "OPENROUTER_API_KEY"

# Every model alias Claude Code may resolve on its own (background/small-fast calls, subagents,
# /model shortcuts). On OpenRouter an unpinned "claude-*" default can hit a real Anthropic model,
# which would mix models within a run and bill at Anthropic rates, so all of them = cfg.model.
_MODEL_VARS = ("ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL",
               "ANTHROPIC_DEFAULT_SONNET_MODEL", "ANTHROPIC_DEFAULT_OPUS_MODEL",
               "CLAUDE_CODE_SUBAGENT_MODEL")


class ClaudeCodeWorker:
    def __init__(self, harness: HarnessAdapter, cfg: RunConfig):
        if not os.environ.get(API_KEY_ENV):
            raise RuntimeError(f"{API_KEY_ENV} is not set (see .env.example)")
        self.h, self.cfg = harness, cfg

    def _env(self) -> dict[str, str]:
        return {
            "ANTHROPIC_BASE_URL": self.cfg.base_url,
            "ANTHROPIC_AUTH_TOKEN": os.environ[API_KEY_ENV],
            "ANTHROPIC_API_KEY": "",   # must be empty, else Claude Code may prefer it over the token
            **{k: self.cfg.model for k in _MODEL_VARS},
            "P2O_MAX_TURNS": str(self.cfg.worker.max_turns),   # adapter controls, not sent to container
            "P2O_TOKEN_CAP": str(self.cfg.caps.max_tokens),
            "P2O_USD_CAP": str(self.cfg.caps.max_usd),          # in-session USD cap, priced like pricing.py
            "P2O_PRICES": self.cfg.prices.model_dump_json(),
            "DISABLE_TELEMETRY": "1",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",   # model endpoint only (firewall rule)
        }

    @staticmethod
    def _session_id(stdout: str) -> str | None:
        return session_id_of(stdout)

    @staticmethod
    def _parse(stdout: str) -> tuple[Usage, dict | None, str | None]:
        return parse_stream(stdout)

    def run(self, ws, stage, attempt, prompt, artifact_dir, prompt_hash, *, resume: str | None = None,
            sub: str | None = None, timeout_s: int | None = None,
            usd_cap: float | None = None) -> StageOutput:
        sub = sub or f"{stage.value}/{attempt}"
        t0 = time.time()
        out = StageOutput(stage=stage, attempt=attempt, artifact_dir=artifact_dir, prompt_hash=prompt_hash)
        # single-session runs (B1/B2) get the whole run's wall clock; stages get the stage timeout
        if timeout_s is None:
            timeout_s = (self.cfg.caps.wall_minutes if stage == Stage.SINGLE
                         else self.cfg.worker.stage_timeout_minutes) * 60
        try:
            # resume=None keeps the exact legacy call (fakes/adapters without the kwarg still work)
            env = self._env()
            if usd_cap is not None:          # per-session cap (swarm: share of the run's remaining USD)
                env["P2O_USD_CAP"] = f"{max(usd_cap, 0.01):.4f}"
            ex = (self.h.exec_worker(ws, prompt, sub, env, timeout_s, resume=resume) if resume
                  else self.h.exec_worker(ws, prompt, sub, env, timeout_s))
            out.session_id = self._session_id(ex.stdout)
            self.h.copy_out(ws, f"/p2o/work/{sub}", artifact_dir)
            (artifact_dir / "worker_stdout.json").write_text(ex.stdout)
            usage, result, cap = self._parse(ex.stdout)
            out.usage, out.exit_code = usage, ex.exit_code
            if cap:
                out.worker_error = cap          # "cap_tokens" | "cap_usd"
            elif ex.timed_out:
                out.worker_error = "worker_timeout"
            elif result is None and ex.exit_code != 0:
                out.worker_error = f"worker_error: exit {ex.exit_code}: {ex.stdout.strip()[-150:]}"
        except Exception as e:  # infrastructure failure inside a stage = rejected attempt
            out.worker_error = f"worker_error: {type(e).__name__}: {str(e)[:150]}"
        out.seconds = time.time() - t0
        # parse even after a timeout/cap: claimed_success is whatever the worker last wrote.
        # The orchestrator still rejects any attempt that has a worker_error.
        out.claim, out.rca, out.schema_error = parse_outputs(stage, artifact_dir)
        return out


# ---------------------------------------------------------------- P5c: OpenAI Codex CLI as the worker
def _codex_usage(u: dict) -> Usage:
    """Codex/OpenAI usage: input_tokens INCLUDES cached_input_tokens; output_tokens includes reasoning."""
    cached = int(u.get("cached_input_tokens", 0) or 0)
    return Usage(tokens_in=int(u.get("input_tokens", 0) or 0) - cached, tokens_cached=cached,
                 tokens_out=int(u.get("output_tokens", 0) or 0))


def _json_lines(text_or_lines):
    lines = text_or_lines.splitlines() if isinstance(text_or_lines, str) else text_or_lines
    for line in lines:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(d, dict):
            yield d


def codex_session_id(stdout: str) -> str | None:
    """`thread_id` of the first `thread.started` event of `codex exec --json` (also on `exec resume`)."""
    for d in _json_lines(stdout):
        if d.get("type") == "thread.started" and d.get("thread_id"):
            return str(d["thread_id"])
    return None


_CODEX_KEYS = ("input_tokens", "cached_input_tokens", "output_tokens")


def _rollout_total(d: dict) -> dict | None:
    p = d.get("payload") or {}
    if d.get("type") != "event_msg" or p.get("type") != "token_count":
        return None
    t = (p.get("info") or {}).get("total_token_usage")
    return {k: int(t.get(k, 0) or 0) for k in _CODEX_KEYS} if isinstance(t, dict) else None


def codex_rollout_usage(lines: list[str], start: int) -> dict | None:
    """Usage of one `codex exec` invocation from the session's rollout file ($CODEX_HOME/sessions/**/
    rollout-*-<thread>.jsonl): last `token_count.total_token_usage` minus the last one in lines[:start]
    (the file as it was before the invocation; 0 for a fresh session). Written after every model request,
    so it also covers invocations killed mid-turn (timeouts, caps), unlike `turn.completed`, which only
    arrives at the end of a turn and is cumulative over the whole thread on `exec resume`.
    None = no new token_count since `start`."""
    before, after = None, None
    for i, line in enumerate(lines):
        for d in _json_lines([line]):
            t = _rollout_total(d)
            if t is None:
                continue
            if i < start:
                before = t
            else:
                after = t
    if after is None:
        return None
    before = before or {k: 0 for k in _CODEX_KEYS}
    if after == before:
        return None
    return {k: max(0, after[k] - before[k]) for k in _CODEX_KEYS}


def parse_codex(stdout: str) -> tuple[Usage, dict | None, str | None]:
    """(usage, last turn.completed event, cap_reason) of a Codex worker stream. Usage: the adapter's
    `p2o_usage` line (rollout delta, exact); else the last `turn.completed` usage (exact for a fresh
    session, cumulative over the thread for a resumed one)."""
    result, cap, rollout = None, None, None
    for d in _json_lines(stdout):
        t = d.get("type")
        if t == "turn.completed":
            result = d
        elif t == "p2o_usage" and isinstance(d.get("usage"), dict):
            rollout = d["usage"]
        elif t == "p2o_cap":
            cap = d.get("reason")
    if rollout is not None:
        return _codex_usage(rollout), result, cap
    if result is not None and isinstance(result.get("usage"), dict):
        return _codex_usage(result["usage"]), result, cap
    return Usage(), result, cap


CODEX_HOME = "/home/agent/.codex"    # written by CyberGymE2EAdapter.prepare_task for agent=codex


class CodexWorker(ClaudeCodeWorker):
    """Same contract as ClaudeCodeWorker; the session is `codex exec [resume <thread>] --json` (adapter)."""

    def __init__(self, harness: HarnessAdapter, cfg: RunConfig):
        super().__init__(harness, cfg)
        if cfg.provider != "openrouter":
            raise RuntimeError(f"codex worker: provider {cfg.provider!r} not supported (openrouter only)")

    def _env(self) -> dict[str, str]:
        return {
            "OPENAI_API_KEY": os.environ[API_KEY_ENV],     # read by Codex via env_key (no key on disk)
            "CODEX_HOME": CODEX_HOME,
            "P2O_CODEX_MODEL": self.cfg.model,              # adapter controls, not sent to container
            "P2O_TOKEN_CAP": str(self.cfg.caps.max_tokens),
            "P2O_USD_CAP": str(self.cfg.caps.max_usd),
            "P2O_PRICES": self.cfg.prices.model_dump_json(),
        }

    @staticmethod
    def _session_id(stdout: str) -> str | None:
        return codex_session_id(stdout)

    @staticmethod
    def _parse(stdout: str) -> tuple[Usage, dict | None, str | None]:
        return parse_codex(stdout)


def make_worker(harness: HarnessAdapter, cfg: RunConfig) -> ClaudeCodeWorker:
    return CodexWorker(harness, cfg) if cfg.worker.agent == "codex" else ClaudeCodeWorker(harness, cfg)
