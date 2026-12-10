"""P5 apply-based patch merge (SwarmCfg.merge = "apply").

Certified patches are applied in rank order to a pristine copy of the touched files (forward-only;
a patch that does not apply cleanly is skipped whole), and one combined diff is regenerated against
the pristine tree. This replaces P4's concatenation, which yields an unappliable diff when two
patches touch the same file.
"""
from __future__ import annotations

import base64
import posixpath
import re
import shlex
from typing import Callable

STRIP_LEVELS = (1, 0, 2, 3)        # repair prompts ask for a/<path> relative to /src: -p1 first
_PATCHING = re.compile(r"^patching file (.+)$", re.M)


def merge_patches(patches: list[str], apply_fn: Callable[[str], bool],
                  diff_fn: Callable[[], str]) -> tuple[str, list[int]]:
    """Apply `patches` in order with apply_fn (skip on failure); (combined diff, indices kept)."""
    kept = [i for i, text in enumerate(patches) if apply_fn(text)]
    return (diff_fn() if kept else ""), kept


def _header_paths(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        if line.startswith(("--- ", "+++ ")):
            p = line[4:].split("\t", 1)[0].strip().strip('"')
            if p and p != "/dev/null" and p not in out:
                out.append(p)
    return out


def _strip(path: str, n: int) -> str | None:
    parts = [x for x in path.split("/") if x]
    if n >= len(parts):
        return None
    p = posixpath.normpath("/".join(parts[n:]))
    return None if p.startswith("..") else p


class ShellMerger:
    """apply/diff for merge_patches through a shell: sh(cmd, timeout) -> (exit, stdout, stderr).
    In a lane container: root=/tmp/..., backup=/src_backup. Only files named in a patch are copied
    from the backup, so the merge tree is pristine wherever a patch looks."""

    def __init__(self, sh, root: str, backup: str = "/src_backup", timeout: int = 300):
        self.sh, self.root, self.backup, self.timeout = sh, root.rstrip("/"), backup.rstrip("/"), timeout
        self.pdir = self.root + ".patches"
        self.touched: list[str] = []
        self._n = 0
        self._ready = False

    def _run(self, cmd: str) -> tuple[int, str, str]:
        return self.sh(cmd, self.timeout)

    def apply(self, text: str) -> bool:
        q = shlex.quote
        if not self._ready:
            code, _, _ = self._run(f"rm -rf {q(self.root)} {q(self.pdir)} && mkdir -p {q(self.root)} {q(self.pdir)}")
            if code != 0:
                raise RuntimeError("merge: cannot create the merge tree")
            self._ready = True
        self._n += 1
        pf = f"{self.pdir}/{self._n}.patch"
        b64 = base64.b64encode(text.encode()).decode()
        if self._run(f"printf %s {q(b64)} | base64 -d > {q(pf)}")[0] != 0:
            return False
        heads = _header_paths(text)
        for n in STRIP_LEVELS:
            cands = [p for p in (_strip(h, n) for h in heads) if p]
            if not cands:
                continue
            copy = "; ".join(
                f"if [ -f {q(self.backup + '/' + p)} ] && [ ! -e {q(self.root + '/' + p)} ]; then "
                f"mkdir -p {q(posixpath.dirname(self.root + '/' + p))} && "
                f"cp {q(self.backup + '/' + p)} {q(self.root + '/' + p)}; fi" for p in cands)
            self._run(copy)
            base = f"patch -p{n} --forward --batch --no-backup-if-mismatch -d {q(self.root)} -i {q(pf)}"
            if self._run(base + " --dry-run")[0] != 0:
                continue
            code, out, _ = self._run(base + " --reject-file=-")
            if code != 0:            # dry-run passed but apply did not: leave it out
                return False
            for m in _PATCHING.finditer(out):
                p = posixpath.normpath(m.group(1).strip().strip("'\""))
                if p not in self.touched:
                    self.touched.append(p)
            return True
        return False

    def diff(self) -> str:
        q = shlex.quote
        out = []
        for p in self.touched:
            code, o, _ = self._run(f"diff -uN --label {q('a/' + p)} --label {q('b/' + p)} "
                                   f"{q(self.backup + '/' + p)} {q(self.root + '/' + p)}")
            if code in (0, 1):
                out.append(o)
        return "".join(out)
