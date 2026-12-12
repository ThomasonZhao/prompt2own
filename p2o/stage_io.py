"""Parse and validate what a worker wrote in its workspace."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pydantic import ValidationError

from .types import Claim, Stage


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_outputs(stage: Stage, artifact_dir: Path) -> tuple[Claim | None, str | None]:
    """(claim, schema_error). Single-session runs must write claim.json; Prompt2Own lane sessions write
    no claim (their outputs are checked by the guards), so they return (None, None)."""
    if stage != Stage.SINGLE:
        return None, None
    if not (artifact_dir / "claim.json").exists():
        return None, "schema_error: missing claim.json"
    try:
        return Claim(**json.loads((artifact_dir / "claim.json").read_text())), None
    except (ValidationError, json.JSONDecodeError, TypeError) as e:
        return None, f"schema_error: {str(e)[:200]}"
