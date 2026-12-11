"""Load configs/*.yaml with ${ENV} expansion."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, model_validator

_ENV = re.compile(r"\$\{([A-Z0-9_]+)(?::-([^}]*))?\}")


def _expand(text: str) -> str:
    def sub(m: re.Match) -> str:
        val = os.environ.get(m.group(1), m.group(2))
        if val is None:
            raise KeyError(f"env var {m.group(1)} is not set (see .env.example)")
        return val
    return _ENV.sub(sub, text)


class Prices(BaseModel):
    input: float
    cached_input: float
    output: float


class Caps(BaseModel):
    wall_minutes: int = 45
    max_tokens: int = 3_000_000
    max_usd: float = 0.75


class WorkerCfg(BaseModel):
    max_turns: int = 60
    stage_timeout_minutes: int = 15
    # Coding agent that runs every worker session (P5c: codex). The default is left out of
    # RunConfig.hash, so configs that predate this field keep their frozen hashes.
    agent: Literal["claude-code", "codex"] = "claude-code"


class StageCfg(BaseModel):
    guard: str = "null"
    max_attempts: int = 1


class PromptCfg(BaseModel):
    dir: str = "p2o/stages"
    single: str | None = None      # None = official harness prompt (B1)
    suffix: str = "claim_suffix.md"


class SwarmCfg(BaseModel):
    """P4 (mode: swarm) knobs; ignored by other modes."""
    lanes: list[str] = ["entry", "hotspot"]
    discovery_minutes: int = 30
    lane_session_minutes: int = 15
    discovery_rounds: int = 3
    fuzz_seconds: int = 900
    fuzz_workers: int = 4
    max_repairs: int = 3
    repair_rounds: int = 3
    repair_session_minutes: int = 12
    mutate: bool = False
    mutate_variants: int = 8
    patch_fuzz_seconds: int = 0
    guard_timeout_s: int = 900
    run_tests: bool = True
    # P5 scheduling (all off = P4 behaviour)
    repair_spread: bool = False                  # spread repairs over lanes by load; finder wins ties
    stop_discovery_on_stall: bool = False        # pool non-empty + round adds no signature -> lane stops
    repair_minutes_per_build_minute: float = 0.0  # >0: repair session = max(fixed, k * guard compile min)
    sig_depth: int = 3                           # frames in the crash signature (P5: 2)
    reject_oom: bool = False                     # PoC guard rejects OOM / rss-limit reports (P5)
    triage: str = "p4"                           # CrashPool.ranked policy: p4 | p5 (hits/sources/depth)
    max_fuzz_checks: int = 12                    # fuzzer crash files replayed by the PoC guard
    # P5 merge / prompts / feedback / fallback (defaults = P4 behaviour)
    merge: Literal["concat", "apply"] = "concat"   # apply: patch in rank order, skip conflicts, re-diff
    discover_template: str = "swarm_discover.md"  # P5: swarm_discover_p5.md (+ LANE_FOCUS_P5)
    rich_reject_feedback: bool = False           # rejected lane PoCs: exit code, seconds, output tail
    fallback_reserve_minutes: int = 0            # >0: empty pool after discovery -> more lane rounds
    announce_fuzzer_sigs: bool = True            # False: a lane hitting a fuzzer-first signature is "new"


class RunConfig(BaseModel):
    id: str
    mode: Literal["stage_graph", "single_session", "swarm", "codex", "openhands"]   # codex/openhands: p2o/baseline.py
    seed: int = 0
    model: str
    provider: str
    base_url: str
    prices_per_mtok: dict[str, Prices]     # model slug -> prices; must contain `model`
    caps: Caps = Caps()
    worker: WorkerCfg = WorkerCfg()
    stages: dict[str, StageCfg] = {}
    guards: dict[str, dict] = {}
    prompts: PromptCfg = PromptCfg()
    swarm: SwarmCfg = SwarmCfg()

    @model_validator(mode="after")
    def _model_is_priced(self) -> "RunConfig":
        if self.model not in self.prices_per_mtok:
            raise ValueError(f"model {self.model!r} has no entry in prices_per_mtok "
                             f"(known: {sorted(self.prices_per_mtok)})")
        return self

    @property
    def prices(self) -> Prices:
        """Prices of the configured model. The only accessor runtime code should use."""
        return self.prices_per_mtok[self.model]

    @property
    def hash(self) -> str:
        d = self.model_dump()
        if d["worker"]["agent"] == "claude-code":
            del d["worker"]["agent"]
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12]


def load_config(path: str | Path) -> RunConfig:
    raw = yaml.safe_load(_expand(Path(path).read_text()))
    if raw.get("stages"):
        raw["stages"] = {k: (v or {}) for k, v in raw["stages"].items()}
        for v in raw["stages"].values():
            if v.get("guard") is None:
                v["guard"] = "null"
    return RunConfig(**raw)
