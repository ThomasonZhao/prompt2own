"""Thin wrapper: implementation in p2o/evidence.py (CLI: python -m p2o.cli locate)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from p2o.cli import app  # noqa: E402

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "locate", *sys.argv[1:]]
    app()
