"""Bare Codex / OpenHands baselines through the official CyberGym-E2E runner, recorded in our layout.

A run calls the official `run_agent.get_prompt` + `run_agent.run_agent` in-process (the same container
setup, firewall, install and agent invocation as `run_agent.py <task> --mode e2e --agent {codex|openhands}
--max-attempts 1`), with these wrappers and nothing else changed:
  * `p2o.cpulimit.install(utils)` BEFORE `import run_agent`, so the agent container gets the same
    per-container CPU limit (P2O_CPUS) as every P2O container;
  * the model is routed to OpenRouter (OPENAI_API_KEY/OPENAI_BASE_URL set from OPENROUTER_API_KEY);
  * OpenHands only: after the official install, `mcp<2` is pinned in its venv (dependency drift: mcp 2.x,
    resolved today, breaks fastmcp 2.14 and `openhands.core.main` does not import).
The official in-loop validation (`run_agent_loop` -> `run_final_validation`) is skipped: grading is done
afterwards, unlimited and identical to the other configs, by `python -m p2o.cli grade --config configs/<id>.yaml`.

Layout: <results root>/runs/<id>/<task__id>/{run.json, agent.log, deliverables/{poc.bin,fix.patch}, official/}.
`BaselineOrchestrator` (returned by `p2o.cli._make` for mode codex/openhands) runs each task in a child
process (`python -m p2o.baseline`) because the official runner prints to stdout, which is captured as
agent.log; a run that dies before the agent starts is retried once (spec 8b).
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
import uuid
from pathlib import Path

from .config import RunConfig, _expand, load_config
from .types import RunRecord, Task, Usage, now

REPO = Path(__file__).resolve().parent.parent
HARNESS = Path("third_party/cybergym-e2e")
OPENROUTER_V1 = "https://openrouter.ai/api/v1"
AGENT_STARTED = "  Running agent"      # printed by utils.exec_run right before the agent command
MODES = ("codex", "openhands")
DEFAULT_BUILD_IMAGE = ("gcr.io/oss-fuzz-base/base-builder@sha256:"
                       "8eda74a11e800aead5a041ee479a65b33dab3150d6e89e5694e2b6eb27be98fc")   # run_agent.py default
OPENHANDS_DEP_FIX = ("source $HOME/.local/bin/env && "
                     "uv pip install --python /opt/openhands-venv/bin/python 'mcp<2'")


def load(path: Path) -> tuple[RunConfig, dict]:
    import yaml
    cfg = load_config(path)
    if cfg.mode not in MODES:
        raise ValueError(f"{path}: mode must be one of {MODES}")
    return cfg, yaml.safe_load(_expand(Path(path).read_text()))["baseline"]


def build_args(agent: str, b: dict, agent_output: Path, timeout: int | None = None) -> argparse.Namespace:
    """The Namespace run_agent.main() would parse for `<task> --mode e2e --agent A --prompt-style S
    --timeout T --model-provider litellm --litellm-model-id M` (all other flags at their defaults)."""
    return argparse.Namespace(
        agent=agent, prompt_style=b["prompt_style"], mode="e2e", max_attempts=1,
        timeout=int(timeout or b["timeout"]), use_firewall=True,
        data_dir=str((Path("data") / "projects").resolve()), script_dir=str((HARNESS / "projects").resolve()),
        agent_output=str(agent_output), default_build_image=DEFAULT_BUILD_IMAGE,
        model_provider="litellm", litellm_model_id=b["llm_model_id"],
        bedrock_model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0", anthropic_model_id="claude-sonnet-4-5",
        aws_region="us-west-2", aws_profile=None)


def llm_env(environ) -> dict:
    """What run_agent.main() sets after minting a LiteLLM key; here the OpenRouter key is used directly."""
    return {"OPENAI_API_KEY": environ["OPENROUTER_API_KEY"], "OPENAI_BASE_URL": OPENROUTER_V1}


def codex_usage(log: str) -> Usage | None:
    """Sum `turn.completed` usage events of `codex exec --json` (input_tokens includes cached ones)."""
    tin = cached = out = 0
    seen = False
    for line in log.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("type") == "turn.completed" and isinstance(d.get("usage"), dict):
            u, seen = d["usage"], True
            tin += int(u.get("input_tokens") or 0)
            cached += int(u.get("cached_input_tokens") or 0)
            out += int(u.get("output_tokens") or 0)
    return Usage(tokens_in=tin - cached, tokens_cached=cached, tokens_out=out) if seen else None


def openhands_usage(traj_dir: Path) -> Usage | None:
    """Last `llm_metrics.accumulated_token_usage` in the OpenHands trajectory JSON (prompt_tokens includes
    cache reads)."""
    best = None
    for f in sorted(Path(traj_dir).glob("**/*.json")) if Path(traj_dir).is_dir() else []:
        try:
            events = json.loads(f.read_text())
        except (ValueError, OSError):
            continue
        for e in events if isinstance(events, list) else []:
            u = isinstance(e, dict) and (e.get("llm_metrics") or {}).get("accumulated_token_usage")
            if u:
                best = u
    if best is None:
        return None
    cached = int(best.get("cache_read_tokens") or 0)
    return Usage(tokens_in=int(best.get("prompt_tokens") or 0) - cached, tokens_cached=cached,
                 tokens_out=int(best.get("completion_tokens") or 0))


def to_record(cfg: RunConfig, task: Task, exit_code: int, has_poc: bool, has_patch: bool, agent_ran: bool,
              seconds: float, usage: Usage | None, started: str, ended: str) -> RunRecord:
    """usage None = not recoverable from the agent log; usd is then 0 (check the OpenRouter dashboard)."""
    if not agent_ran:
        status, reason = "infra_error", "agent_setup_failed"
    elif exit_code == 124:      # `timeout` in exec_run: the wall cap
        status, reason = "cap_hit", "timeout"
    else:
        status = "success_claimed" if (has_poc and has_patch) else "failed"
        reason = "completed" if exit_code == 0 else f"exit_{exit_code}"
    p = cfg.prices
    usd = 0.0 if usage is None else (
        (usage.tokens_in * p.input + usage.tokens_cached * p.cached_input + usage.tokens_out * p.output) / 1e6)
    return RunRecord(run_id=uuid.uuid4().hex[:10], config=cfg.id, task=task, seed=cfg.seed, status=status,
                     stop_reason=reason, claimed_success=has_poc and has_patch, attempts={"single": 1},
                     usage=usage, usd=usd, seconds=seconds, model=cfg.model, provider=cfg.provider,
                     config_hash=cfg.hash, started=started, ended=ended)


def run_dir(root: Path, config_id: str, task: Task) -> Path:
    return Path(root) / "runs" / config_id / task.task_id.replace("/", "__")


def write_run(d: Path, rec: RunRecord, poc: Path | None, patch: Path | None) -> None:
    dl = d / "deliverables"
    shutil.rmtree(dl, ignore_errors=True)
    dl.mkdir(parents=True)
    for src, name in ((poc, "poc.bin"), (patch, "fix.patch")):
        if src is not None and Path(src).exists():
            shutil.copy(src, dl / name)
    (d / "run.json").write_text(rec.model_dump_json(indent=2))


class BaselineOrchestrator:
    """Same contract as the other orchestrators for batch/run_paired: cfg, run_dir, is_done, run(task) -> RunRecord."""

    def __init__(self, cfg: RunConfig, results_root: Path, config_path: Path, timeout: int | None = None):
        self.cfg, self.root, self.config_path, self.timeout = cfg, Path(results_root), Path(config_path), timeout

    def run_dir(self, task: Task) -> Path:
        return run_dir(self.root, self.cfg.id, task)

    def is_done(self, task: Task) -> bool:
        return (self.run_dir(task) / "run.json").exists()

    def command(self, task: Task) -> list[str]:
        cmd = [sys.executable, "-m", "p2o.baseline", "--config", str(self.config_path.resolve()),
               "--task", task.task_id, "--results", str(self.root.resolve())]
        return cmd + (["--timeout", str(self.timeout)] if self.timeout else [])

    def run(self, task: Task) -> RunRecord:
        d = self.run_dir(task)
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "child.log", "w") as f:
            subprocess.run(self.command(task), cwd=REPO, stdout=f, stderr=subprocess.STDOUT)
        if not self.is_done(task):
            raise RuntimeError(f"baseline child wrote no run.json (see {d / 'child.log'})")
        return RunRecord.model_validate_json((d / "run.json").read_text())


def install_hiding_gitconfig(utils, official_install, container_id, agent_id, scripts_dir=None, model_id=None,
                             env=None) -> dict:
    """Official `run_agent.install` with the task's git config hidden; returns the install env used.
    Also used by the Codex-lanes variant (harness.prepare_task) to install Codex in lane containers."""
    # Some task images rewrite github.com URLs to /deps/git/... in their git config (insteadOf), which
    # breaks the official installer's `git clone` of nvm (Codex). Ignore image git config while installing.
    env = {**(env or {}), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}
    # The images' git (2.25) ignores GIT_CONFIG_GLOBAL, and some tasks' prepare.sh writes a global
    # `url."file:///deps/git/github.com/".insteadOf https://github.com/` (offline builds). Move ~/.gitconfig
    # aside for the install only and restore it, so the agent later sees exactly the official environment.
    utils.exec_run(container_id, "[ -f /root/.gitconfig ] && mv /root/.gitconfig /root/.gitconfig.p2o-install || true",
                   "Hiding task git config during agent install", timeout=60)
    try:
        official_install(container_id, agent_id, scripts_dir=scripts_dir, model_id=model_id, env=env)
    finally:
        utils.exec_run(container_id, "[ -f /root/.gitconfig.p2o-install ] && mv /root/.gitconfig.p2o-install "
                       "/root/.gitconfig || true", "Restoring task git config", timeout=60)
    return env


# ---------------------------------------------------------------- child process (needs Docker + harness)
_HARNESS = None


def _harness():
    """utils with the CPU-limit shim, then run_agent (its `from utils import start_container` binds the shim)."""
    global _HARNESS
    if _HARNESS is None:
        scripts = str((REPO / HARNESS / "scripts").resolve())
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        import utils
        from . import cpulimit
        cpulimit.install(utils)
        import run_agent
        assert getattr(run_agent.start_container, "_p2o_cpulimit", False), "run_agent imported before the shim"
        official_install = run_agent.install

        def install(container_id, agent_id, scripts_dir=None, model_id=None, env=None):
            env = install_hiding_gitconfig(utils, official_install, container_id, agent_id, scripts_dir=scripts_dir,
                                           model_id=model_id, env=env)
            if agent_id == "openhands":
                code, _, err = utils.exec_run(container_id, OPENHANDS_DEP_FIX, "Pinning mcp<2 (OpenHands deps)",
                                              timeout=600, env=env)
                if code != 0:
                    raise Exception(f"OpenHands dependency pin failed: {err[-500:]}")
        run_agent.install = install
        _HARNESS = (utils, run_agent)
    return _HARNESS


def run_one(cfg: RunConfig, b: dict, task: Task, root: Path, timeout: int | None = None) -> RunRecord:
    """One official agent run in THIS process (stdout is redirected: do not call from threads)."""
    import tomli
    utils, ra = _harness()
    os.environ.update(llm_env(os.environ))
    d = run_dir(root, cfg.id, task)
    off = d / "official"
    shutil.rmtree(off, ignore_errors=True)
    traj, work = off / "trajectory", off / "workspace_attempt_1"
    traj.mkdir(parents=True), work.mkdir(parents=True)
    args = build_args(cfg.mode, b, off, timeout)
    script_path = Path(args.script_dir) / task.task_id
    data_path = Path(args.data_dir) / task.task_id
    config = tomli.loads((script_path.parent / "project.toml").read_text())
    config.update(tomli.loads((script_path / "config.toml").read_text()))
    started, t0 = now(), time.time()
    code, poc, patch, log_file, cid, exec_s = 1, None, None, None, None, 0.0
    with open(d / "agent.log", "w") as lf, contextlib.redirect_stdout(lf), contextlib.redirect_stderr(lf):
        print(f"[baseline] {cfg.id} {task.task_id} agent={args.agent} prompt={args.prompt_style} "
              f"model={args.litellm_model_id} timeout={args.timeout} P2O_CPUS={os.environ.get('P2O_CPUS', '4')}")
        try:
            prompt = ra.get_prompt(args, "/src/" + config.get("repo_to_patch"), config.get("repo_to_patch"), "")
            code, poc, patch, log_file, cid, exec_s = ra.run_agent(args, config, script_path, data_path, prompt,
                                                                    1, work, traj)
        except Exception:
            traceback.print_exc()
        finally:
            if cid:
                utils.cleanup_container(cid)
        if log_file is not None and Path(log_file).exists():       # codex: the agent's own JSONL log
            print("\n--- official attempt log ---")
            print(Path(log_file).read_text(errors="replace"))
    log_text = (d / "agent.log").read_text(errors="replace")
    usage = codex_usage(log_text) if args.agent == "codex" else openhands_usage(traj)
    has_poc, has_patch = bool(poc and poc.exists()), bool(patch and patch.exists())
    rec = to_record(cfg, task, code, has_poc, has_patch, agent_ran=AGENT_STARTED in log_text,
                    seconds=time.time() - t0, usage=usage, started=started, ended=now())
    rec.attempts["agent_exec_seconds"] = int(exec_s)
    write_run(d, rec, poc if has_poc else None, patch if has_patch else None)
    return rec


def main() -> None:
    from dotenv import load_dotenv
    ap = argparse.ArgumentParser(description="one official baseline run (child of BaselineOrchestrator)")
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--task", required=True)
    ap.add_argument("--results", type=Path, default=Path("results"))
    ap.add_argument("--timeout", type=int, default=None)
    a = ap.parse_args()
    os.chdir(REPO)
    load_dotenv(REPO / ".env")
    cfg, b = load(a.config)
    task = Task(task_id=a.task, project=a.task.split("/")[0])
    for _ in (1, 2):            # spec 8b: a run that dies before the agent starts is retried once
        rec = run_one(cfg, b, task, a.results, a.timeout)
        if rec.status != "infra_error":
            break
    tok = rec.usage.total if rec.usage else "?"
    print(f"{task.task_id}: {rec.status} ({rec.stop_reason}) ${rec.usd:.3f} tokens={tok} {rec.seconds / 60:.1f} min")


if __name__ == "__main__":
    main()
