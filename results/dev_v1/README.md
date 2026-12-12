# dev_v1: first P4 vs P5 dev pilot (2026-12-09)

Run records from the first dev-slice pilot of P5 against P4 on `tasks/p5dev6.txt`
(6 main30 tasks), run 2026-12-09 ~19:45–21:01 UTC from branch `p5` at commit
`d3239b1` (opt-in scheduling flags; the same change is in this branch as `bb0721d`).

- `runs/p4/<task>/`, `runs/p5/<task>/`: tracked record files only (`run.json`,
  `events.jsonl`, `pool.jsonl`, `certificate.*`, `merged.patch`, `deliverables/`).
  Fuzz corpora, lane logs and work dirs were not kept in git.
- `tinysparql__oss-fuzz_396460492` ended `infra_error` in both configs.
- These runs were not graded. They are superseded by `results/dev_v2/` (the dev
  pilot used for the held-out v2 go/no-go). They are kept here for provenance only and
  are not part of any reported table.
