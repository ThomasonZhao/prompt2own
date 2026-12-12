"""Prompt templates (p2o/stages/).

Templates use {placeholders} (src_path, workspace, ...). The rendered prompt's hash is logged per session;
editing a template changes it, so do not edit the templates of a frozen configuration.
"""
from __future__ import annotations

import hashlib
from pathlib import Path


class _Safe(dict):
    def __missing__(self, k):
        return "{" + k + "}"


def prompt_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def templates_hash(prompt_dir: str | Path) -> str:
    """Hash of every template file: shows whether templates changed between runs (rendered
    prompts differ per task, so per-attempt prompt hashes cannot show that)."""
    h = hashlib.sha256()
    for f in sorted(Path(prompt_dir).glob("*.md")):
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()[:12]


def load(prompt_dir: str | Path, name: str) -> str:
    return (Path(prompt_dir) / name).read_text()


def render_single(prompt_dir: str | Path, base_prompt: str, suffix_name: str, workspace: str) -> str:
    return base_prompt + "\n\n" + load(prompt_dir, suffix_name).format_map(_Safe(workspace=workspace))
