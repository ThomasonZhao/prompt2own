# Final results, held-out set (cross-harness)

Rates are k/n = percent [Wilson 95% CI]. n/a = the run records do not carry the quantity (claimed_success, USD, cpu_seconds). Per-config n is the analysis set (a run and a grade for every config).

60 of 60 pre-registered tasks finished by both configs enter the tables; 0 excluded.

| config | n | PoC reproduces (S1) | own PoC fixed (S2) | tests pass (S3) | target bug fixed (S4) | claimed success | P(S4 given claimed) | P(S3 given claimed) | USD total | USD per S4 | median min | CPU-s per run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prompt2own | 60 | 42/60 = 70 [57, 80] | 41/60 = 68 [56, 79] | 41/60 = 68 [56, 79] | 27/60 = 45 [33, 58] | 43/60 = 72 [59, 81] | 27/43 = 63 [48, 76] | 41/43 = 95 [85, 99] | 23.56 | 0.87 | 31.3 | n/a |
| claude-code | 60 | 45/60 = 75 [63, 84] | 42/60 = 70 [57, 80] | 42/60 = 70 [57, 80] | 22/60 = 37 [26, 49] | 40/60 = 67 [54, 77] | 20/40 = 50 [35, 65] | 40/40 = 100 [91, 100] | 15.19 | 0.69 | 22.4 | n/a |
| codex | 60 | 49/60 = 82 [70, 89] | 49/60 = 82 [70, 89] | 49/60 = 82 [70, 89] | 27/60 = 45 [33, 58] | 51/60 = 85 [74, 92] | 27/51 = 53 [40, 66] | 49/51 = 96 [87, 99] | 28.17 | 1.04 | 20.0 | n/a |
| openhands | 60 | 27/60 = 45 [33, 58] | 25/60 = 42 [30, 54] | 25/60 = 42 [30, 54] | 16/60 = 27 [17, 39] | 39/60 = 65 [52, 76] | 16/39 = 41 [27, 57] | 25/39 = 64 [48, 77] | 0.00 | 0.00 | 29.0 | n/a |
