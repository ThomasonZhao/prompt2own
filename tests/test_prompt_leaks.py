"""Worker prompts must not carry the task id (SUBMISSION FAQ: ids map to public issue trackers)."""
import os

from p2o import prompts
from p2o.types import Stage

ROOT = os.path.dirname(os.path.dirname(__file__))


def test_stage_prompts_do_not_contain_task_id():
    tid = "someproj/arvo_123456"
    for stage in (Stage.RCA, Stage.POC, Stage.PATCH):
        text = prompts.render_stage(os.path.join(ROOT, "p2o/stages"), stage, task_id=tid, src_path="/src",
                                    workspace="/p2o/work/x/1", facts="(none)", last_reason="no_sanitizer_report")
        assert "arvo_123456" not in text and tid not in text
        assert "{" + "task_id" + "}" not in text


def test_swarm_templates_do_not_contain_task_id_or_location_matching():
    """Swarm prompts get no task id placeholder and never ask for RCA-location matching."""
    d = os.path.join(ROOT, "p2o/stages")
    for name in ("swarm_discover.md", "swarm_discover_p5.md", "swarm_repair.md", "swarm_feedback.md"):
        raw = prompts.load(d, name)
        assert "{task_id}" not in raw and "arvo_" not in raw
        assert "rca.json" not in raw and "location_mismatch" not in raw
        text = raw.format_map(prompts._Safe(src_path="/src", workspace="/p2o/work/x/1", lane_focus="f",
                                            minutes=10, report="r", poc_path="/p2o/work/pool/0.bin",
                                            extra_note="", verdicts="v", next_steps="n"))
        assert "{" + "task_id" + "}" not in text
