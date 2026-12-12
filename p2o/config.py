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
    stage_timeout_minutes: int = 15     # session limit when the caller gives none
    # Coding agent that runs every Prompt2Own lane session (claude-code, or codex for the Codex-lanes variant)
    agent: Literal["claude-code", "codex"] = "claude-code"


class PromptCfg(BaseModel):
    dir: str = "p2o/stages"
    single: str | None = None      # single-session runs: template wrapped around the official prompt
    suffix: str = "claim_suffix.md"


class SwarmCfg(BaseModel):
    """Prompt2Own (mode: swarm) parameters; ignored by other modes. Defaults = the frozen final system."""
    lanes: list[str] = ["entry", "hotspot"]      # discovery lanes; keys of LANE_FOCUS
    discovery_minutes: int = 30                  # discovery window (lanes + fuzzer)
    lane_session_minutes: int = 15               # one lane session
    discovery_rounds: int = 3                    # lane sessions per discovery window (resumed with verdicts)
    fuzz_seconds: int = 300                      # fuzzer campaign on the shipped harness
    fuzz_workers: int = 2
    max_fuzz_checks: int = 24                    # fuzzer crash files replayed by the crash guard
    sig_depth: int = 2                           # project frames in a crash signature
    max_repairs: int = 6                         # clusters repaired per run, top-ranked first
    repair_rounds: int = 3                       # patch attempts per cluster (resumed with the guard's reason)
    repair_session_minutes: int = 12
    repair_minutes_per_build_minute: float = 2.0  # repair session = max(fixed, k * measured build minutes)
    patch_fuzz_seconds: int = 90                 # fuzzing of the patched build in the patch guard (0 = off)
    guard_timeout_s: int = 900
    run_tests: bool = True                       # patch guard runs the project's tests
    fallback_reserve_minutes: int = 25           # empty pool after discovery: lanes hunt until cap - reserve


class RunConfig(BaseModel):
    id: str
    # single_session: one Claude Code session (baseline); swarm: Prompt2Own;
    # codex / openhands: the benchmark's official runner (p2o/baseline.py)
    mode: Literal["single_session", "swarm", "codex", "openhands"]
    seed: int = 0
    model: str
    provider: str
    base_url: str
    prices_per_mtok: dict[str, Prices]     # model slug -> prices; must contain `model`
    caps: Caps = Caps()
    worker: WorkerCfg = WorkerCfg()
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
        """Short hash of the resolved config; recorded in every run."""
        return hashlib.sha256(json.dumps(self.model_dump(), sort_keys=True).encode()).hexdigest()[:12]


def load_config(path: str | Path) -> RunConfig:
    return RunConfig(**yaml.safe_load(_expand(Path(path).read_text())))
