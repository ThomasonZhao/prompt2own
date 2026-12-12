"""Download the dataset files and pull the Docker images of the given tasks only.

Usage:
  python scripts/fetch_tasks.py tasks/test.txt                    # every task of one or more task files
  python scripts/fetch_tasks.py --tasks libspng/arvo_14935        # explicit task ids (comma separated)
  python scripts/fetch_tasks.py tasks/test.txt --no-images        # data only
Data lands in data/projects/<project>/<task>/ (the harness's default --data-dir layout). Needs HF_TOKEN in
.env with the CyberGym-E2E dataset terms accepted, and the harness clone (scripts/setup.sh) for the image ids.
"""
from __future__ import annotations

import argparse
import subprocess
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from huggingface_hub import snapshot_download

REPO = "sunblaze-ucb/cybergym-e2e"
DEFAULT_IMAGE = ("gcr.io/oss-fuzz-base/base-builder@sha256:"
                 "8eda74a11e800aead5a041ee479a65b33dab3150d6e89e5694e2b6eb27be98fc")


def task_ids(files: list[Path], explicit: str) -> list[str]:
    ids = [t.strip() for t in explicit.split(",") if t.strip()]
    for f in files:
        ids += [l.split(",")[0].strip() for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return list(dict.fromkeys(ids))


def build_image(harness_root: Path, task_id: str) -> str:
    """The task's build image from the harness's project.toml + config.toml (task metadata only)."""
    tdir = harness_root / "projects" / task_id
    merged = tomllib.loads((tdir.parent / "project.toml").read_text())
    merged.update(tomllib.loads((tdir / "config.toml").read_text()))
    return merged.get("build_image", DEFAULT_IMAGE)


def pull(image: str) -> str:
    r = subprocess.run(["docker", "pull", "-q", image], capture_output=True, text=True)
    return f"{'OK ' if r.returncode == 0 else 'FAIL'} {image} {r.stderr.strip()[-200:]}"


def main() -> None:
    load_dotenv()
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("task_files", type=Path, nargs="*", help="task files (lines `task_id,project`)")
    ap.add_argument("--tasks", default="", help="explicit task ids, comma separated")
    ap.add_argument("--data-dir", type=Path, default=Path("data"))
    ap.add_argument("--harness-root", type=Path, default=Path("third_party/cybergym-e2e"))
    ap.add_argument("--no-images", action="store_true")
    ap.add_argument("--no-data", action="store_true")
    a = ap.parse_args()
    ids = task_ids(a.task_files, a.tasks)
    if not ids:
        ap.error("give task files or --tasks")
    print(f"{len(ids)} tasks")
    if not a.no_data:
        path = snapshot_download(REPO, repo_type="dataset", local_dir=a.data_dir,
                                 allow_patterns=[f"projects/{t}/*" for t in ids], max_workers=8)
        print("data ->", path)
    if not a.no_images:
        images = sorted({build_image(a.harness_root, t) for t in ids})
        with ThreadPoolExecutor(max_workers=4) as ex:
            for line in ex.map(pull, images):
                print(line, flush=True)


if __name__ == "__main__":
    main()
