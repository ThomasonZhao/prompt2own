# Observations during held-out runs (no code changes — P4 frozen at `p4-freeze`)

Logged while runs were in progress, for the limitations / future-work section. Not used to change anything.

- **Machine load.** 5 pairs in flight plus grading kept 1-min load at ~90–130 on 19 vCPU (logged per pair in
  `logs/paired_load.jsonl`). Both configs share it, but P4 does more compile work per task (2 lane containers +
  guard builds), so it may be more sensitive to load than B2x.
- **dav1d/arvo_60432 (P4 cap_wall_time, no certificate).** 5 verified crashes by minute 18 (3 lane:hotspot,
  1 lane:entry, 4 fuzzer crash files → pool). Discovery continued to minute 30 because lane:entry kept looking
  for a *new* signature. Both repairs were assigned to lane:hotspot (first source) and ran serially; 3 of 4 repair
  sessions hit the 12-min session limit before writing fix.patch (`missing_artifact`). Design follow-ups:
  end discovery once the pool is non-empty and lanes stop adding signatures; assign repairs across idle lanes;
  scale repair session time with measured compile time.
- **B2x stop reasons** include `schema_error: missing claim.json` (arrow, spice-usbredir) and `cap_tokens`
  (openssl, 20M-token cap incl. cached tokens at $0.69) — same caps as P4.
