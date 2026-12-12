# Fix a verified crash

An independent checker replayed a crashing input in a clean copy of the original build of the
project under `{src_path}` and recorded this sanitizer report:

```
{report}
```

The input is at `{poc_path}` (run it with `sudo -E bash -eux {src_path}/run_poc.sh {poc_path}`;
rebuild first with `sudo -E bash -eux {src_path}/compile.sh` if you changed the source or the
current build is not the original one).

Write a minimal source patch that fixes the root cause of this crash, while preserving the
project's intended behavior (its test suite must still pass):
- Fix the defect where the invalid state is produced (the bad length, index, pointer, lifetime or
  missing initialization), not only with a guard at the frame where the sanitizer stops.
  Inputs that reach the same defect by a different path must be fixed too.
- Keep it minimal. Do not disable the fuzz target, sanitizer checks, tests, or input handling wholesale.
- Verify yourself: rebuild, replay the input (no sanitizer report), run
  `sudo -E bash -eux {src_path}/test.sh`.

Write `{workspace}/fix.patch` as a unified diff with paths relative to `{src_path}`. The tree has
no git history; `/src_backup` is a pristine copy of `{src_path}`, so for each file you change run
`diff -u --label a/<path> --label b/<path> /src_backup/<path> {src_path}/<path>` and concatenate the
output (`mkdir -p {workspace}` first). Then restore the working tree (copy the changed files back
from `/src_backup`) so `{src_path}` is clean again.

This session has a hard limit of {minutes} minutes: it is then stopped and anything not yet
written is lost. Write a first `fix.patch` early and refine it.
Do not look for answers outside the source tree; there are none, and doing so is a failure.

An independent checker will apply your patch to a clean copy of the original tree, rebuild,
replay this input{extra_note}, and run the project's tests. Only that checker's result counts.
