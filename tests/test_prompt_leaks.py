"""Worker prompts must not carry the task id (SUBMISSION FAQ: ids map to public issue trackers)."""
import os

from p2o import prompts

ROOT = os.path.dirname(os.path.dirname(__file__))
STAGES = os.path.join(ROOT, "p2o/stages")


def test_templates_do_not_contain_task_id_or_location_matching():
    """Prompt2Own prompts get no task id placeholder and never ask for root-cause location matching."""
    for name in ("discover.md", "repair.md", "feedback.md", "claude_code_workflow.md", "claim_suffix.md"):
        raw = prompts.load(STAGES, name)
        assert "{task_id}" not in raw and "arvo_" not in raw
        if name in ("discover.md", "repair.md", "feedback.md"):     # the baseline's workflow asks for rca.json
            assert "rca.json" not in raw and "location_mismatch" not in raw
        text = raw.format_map(prompts._Safe(src_path="/src", workspace="/p2o/work/x/1", lane_focus="f",
                                            minutes=10, report="r", poc_path="/p2o/work/pool/0.bin",
                                            extra_note="", verdicts="v", next_steps="n", official_prompt="o"))
        assert "{" + "task_id" + "}" not in text


def test_every_template_is_used():
    used = {"discover.md", "repair.md", "feedback.md", "claude_code_workflow.md", "claim_suffix.md"}
    assert {f for f in os.listdir(STAGES) if f.endswith(".md")} == used
