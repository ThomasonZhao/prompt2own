"""Fuzzer lane: run the task's libFuzzer harness in an offline guard container and collect crashes."""
from __future__ import annotations

import logging
import re
import shlex
import subprocess
from pathlib import Path

from ..types import Task

log = logging.getLogger("p2o.swarm.fuzz")

_NAME_RE = re.compile(r"/out/([A-Za-z0-9_.+-]+)(?=[\s\"']|$)")
_CRASH_PREFIX = "crash-"


def fuzzer_name(run_poc_sh: str) -> str | None:
    """Last `/out/<name>` token in run_poc.sh (the harness binary invoked on $POC_PATH)."""
    m = _NAME_RE.findall(run_poc_sh or "")
    return m[-1] if m else None


def fuzz_cmd(name: str, seconds: int, workers: int, dict_path: str | None) -> str:
    """Shell command (to run under bash as root) fuzzing /out/<name> with run_poc.sh's env exports."""
    d = f" -dict={shlex.quote(dict_path)}" if dict_path else ""
    return (f"eval \"$(grep ^export /src/run_poc.sh)\"; cd /fuzz && /out/{name} -fork={workers} "
            f"-ignore_crashes=1 -max_total_time={seconds} -rss_limit_mb=2560 -timeout=25 "
            f"-artifact_prefix=/fuzz/crashes/{d} /fuzz/corpus")


def run_fuzzer(h, task: Task, seconds: int, workers: int, seeds: list[Path], out_dir: Path,
               image: str | None = None) -> list[Path]:
    """Fuzz for `seconds`; return sorted crash-* files copied into out_dir ([] on any failure)."""
    cid = None
    try:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        script = (h.script_path(task) / "run_poc.sh").read_text()
        name = fuzzer_name(script)
        if not name:
            log.warning("fuzz_error: no fuzzer binary name in run_poc.sh for %s", task.task_id)
            return []
        image = image or h.vulnerable_build(task)[0]
        cid = h._guard_container(image, offline=True)
        h._sh(cid, "sudo mkdir -p /fuzz/corpus /fuzz/crashes && sudo chmod -R a+rwx /fuzz", timeout=60)
        for i, s in enumerate(seeds or []):
            try:
                h.u.copy_to_container(cid, Path(s), f"/fuzz/corpus/seed{i}")
            except Exception as e:  # a bad seed must not kill the lane
                log.warning("fuzz seed %s skipped: %s", s, e)
        # seed corpus: <name>_seed_corpus.zip, else any sibling harness's corpus (same input format)
        h._sh(cid, f"sc=/out/{name}_seed_corpus.zip; [ -f $sc ] || sc=$(ls /out/*_seed_corpus.zip 2>/dev/null | head -1); "
                   "[ -n \"$sc\" ] && sudo unzip -qo -j $sc -d /fuzz/corpus || true", timeout=300)
        _, dout, _ = h._sh(
            cid, f"ls /out/{name}.dict 2>/dev/null || ls /out/*.dict 2>/dev/null | head -1", timeout=30)
        dct = (dout or "").strip().splitlines()
        dict_path = dct[0].strip() if dct else None
        cmd = fuzz_cmd(name, seconds, workers, dict_path)
        code, _, err = h._sh(cid, f"sudo -E bash -c {shlex.quote(cmd)}", timeout=seconds + 120, workdir="/fuzz")
        log.info("fuzz %s exit=%s dict=%s", task.task_id, code, dict_path)
        r = subprocess.run(["docker", "cp", f"{cid}:/fuzz/crashes/.", str(out_dir)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            log.warning("fuzz_error: docker cp failed: %s", r.stderr.strip()[:200])
            return []
        return sorted(p for p in out_dir.iterdir() if p.is_file() and p.name.startswith(_CRASH_PREFIX))
    except Exception as e:
        log.warning("fuzz_error: %s: %s", task.task_id, e)
        return []
    finally:
        if cid:
            try:
                h.u.cleanup_container(cid)
            except Exception:
                pass
