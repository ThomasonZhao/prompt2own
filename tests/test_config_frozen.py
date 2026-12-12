"""The committed configs are the ones the recorded runs used.

Every run record stores a short hash of the resolved config (`config_hash` in run.json). The repository
was cleaned up after the study: configs got descriptive ids and the switches that only selected earlier
designs were removed from the schema. This test rebuilds the config exactly as it was hashed at run time
(old id, removed switches at the values the run used) from today's config file and checks that it gives
the hash recorded in the runs. A change to any remaining setting breaks it.
"""
import hashlib
import json
from pathlib import Path

import pytest

from p2o.config import load_config

CONFIGS = Path(__file__).resolve().parents[1] / "configs"

# Old schema defaults of the Prompt2Own section; every non-Prompt2Own config carried them unchanged.
OLD_SWARM_DEFAULTS = {
    "lanes": ["entry", "hotspot"], "discovery_minutes": 30, "lane_session_minutes": 15, "discovery_rounds": 3,
    "fuzz_seconds": 900, "fuzz_workers": 4, "max_repairs": 3, "repair_rounds": 3, "repair_session_minutes": 12,
    "mutate": False, "mutate_variants": 8, "patch_fuzz_seconds": 0, "guard_timeout_s": 900, "run_tests": True,
    "repair_spread": False, "stop_discovery_on_stall": False, "repair_minutes_per_build_minute": 0.0,
    "sig_depth": 3, "reject_oom": False, "triage": "p4", "max_fuzz_checks": 12, "merge": "concat",
    "discover_template": "swarm_discover.md", "rich_reject_feedback": False, "fallback_reserve_minutes": 0,
    "announce_fuzzer_sigs": True,
}
# Values the frozen Prompt2Own config used for the switches that no longer exist (the code now always
# behaves this way).
REMOVED_SWITCHES = {
    "mutate": False, "mutate_variants": 8, "repair_spread": True, "stop_discovery_on_stall": True,
    "reject_oom": True, "triage": "p5", "merge": "apply", "discover_template": "swarm_discover_p5.md",
    "rich_reject_feedback": True, "announce_fuzzer_sigs": False,
}
# file -> (id at run time, hash recorded in every run of the study)
FROZEN = {
    "prompt2own.yaml": ("p5", "257c8675f956"),
    "prompt2own-codex-lanes.yaml": ("p5c", "30a86c791481"),
    "claude-code.yaml": ("b2x", "aadaca083931"),
    "codex.yaml": ("codex", "c595badc8e43"),
    "openhands.yaml": ("openhands", "81d32fd274dc"),
}
OLD_TEMPLATE_NAMES = {"claude_code_workflow.md": "b2_workflow.md"}


def run_time_hash(name: str) -> str:
    cfg = load_config(CONFIGS / name)
    d = cfg.model_dump()
    d["id"] = FROZEN[name][0]
    d["stages"], d["guards"] = {}, {}                       # stage-graph settings (unused by these configs)
    if d["worker"]["agent"] == "claude-code":               # the default agent was left out of the hash
        del d["worker"]["agent"]
    d["prompts"]["single"] = OLD_TEMPLATE_NAMES.get(d["prompts"]["single"], d["prompts"]["single"])
    if cfg.mode == "swarm":
        d["swarm"] = {**d["swarm"], **REMOVED_SWITCHES}
    else:
        d["swarm"] = dict(OLD_SWARM_DEFAULTS)
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12]


@pytest.mark.parametrize("name", sorted(FROZEN))
def test_config_matches_recorded_runs(name, monkeypatch):
    for var in ("P2O_MODEL", "P2O_PROVIDER", "ANTHROPIC_BASE_URL", "P2O_TOKEN_CAP"):
        monkeypatch.delenv(var, raising=False)
    assert run_time_hash(name) == FROZEN[name][1]


def test_every_config_is_covered():
    assert sorted(p.name for p in CONFIGS.glob("*.yaml")) == sorted(FROZEN)
