# Prompt2Own — final talk outline (3 PM, 2026-12-09)

Slots marked ⟦…⟧ are filled from `results/final/` and `results/posthoc/` once runs are graded.

1. **Problem (1 slide).** Agents claim success they didn't achieve; nobody can hand-check all of it.
   CyberGym-E2E: tests-pass (S3) vs target-fixed (S4) gap for every agent (Opus 4.6: 62.6 → 26.2).
   The benchmark attributes it to "alternative vulnerability discovery" but never measures it.

2. **Midterm lesson (1 slide).** Guards that know nothing the agent doesn't only re-confirm the agent's story;
   false success moved to the edge with the weakest oracle. Reviewer: why stages for baselines? → S1–S4 are
   grader checks, renamed: PoC reproduces / own PoC fixed / tests pass / target bug fixed.

3. **Finding 1 — where false success lives (dev set + held-out).** Self-checking already saturates the
   checkable stages: baseline self-claims failing a check the agent could run: 0/42 (dev) ⟦held-out: x/y⟧.
   Diagnosis of every tests-pass-but-target-missed run: wrong target ⟦a⟧ / incomplete fix ⟦b⟧ / unknown ⟦c⟧
   (first measurement of the benchmark's asserted cause). ⇒ the residual is target-level: needs coverage, not checking.

4. **P4 design (1 slide, diagram).** Guards that add information: parallel Claude Code lanes + fuzzer lane →
   isolated PoC guard → verified crash pool → repair in the finder's resumed session → multi-PoC patch guard →
   merge all certified fixes → certificate. Success is asserted by a guard, not an agent.

5. **Methodology (1 slide).** Same model (GLM-5.3-flash), same $2 / 75-min cap; held-out 40 tasks from unseen
   projects drawn before any run; P4 frozen (`p4-freeze`); paired runs (same start time, load logged);
   pre-registered primaries + Holm; power statement (MDE ≈ ⟦mde⟧ at n=⟦n⟧).

6. **Results (2 slides).** Primary table: S4 McNemar ⟦b/c, p⟧; claim score sign test ⟦+/−/0, p⟧.
   Secondary: four checks with CIs, claim rate / false-success rate / true fixes side by side, $ per S4.
   P4 internals: crashes per task, which source found the fixed crash (lane vs fuzzer), ≥2 fixes merged.

7. **Demo (live, 3 min).** Evidence page for one run (`scripts/render_run.py`): timeline of lanes, fuzzer and
   guard verdicts; crash pool; repair rounds with the guard's feedback; certificate; "agent said vs guard found".
   Candidates: libspng (dev, all 4 checks) and one held-out run ⟦pick: a P4 win and an honest abstention⟧.

8. **Limitations.** n ≤ 40, one seed, one cheap model; main30 is a dev set (design informed by it);
   S4 is itself a proxy (paper calls it diagnostic); certificates check necessary conditions only.

9. **Takeaways.** (i) Verification makes claims auditable but cannot see target-level errors; (ii) coverage-
   oriented multi-agent search is the lever for the residual ⟦supported / not shown at this n⟧;
   (iii) a reusable diagnosis of the S3→S4 gap.
