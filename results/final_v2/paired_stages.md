# Paired stage comparisons (descriptive, no multiplicity adjustment)

S1 PoC reproduces, S2 own PoC fixed, S3 tests pass, S4 target bug fixed. Same analysis set for every pair (n tasks with a run and a grade for every config). count A / count B = tasks passing the stage; A-only / B-only = discordant pairs; p = exact two-sided McNemar. Descriptive only: not pre-registered, no multiplicity claims.

60 of 60 pre-registered tasks finished by both configs enter the tables; 0 excluded.

| pair (A vs B) | stage | n | count A | count B | A-only | B-only | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| p5 vs b2x | S1 | 60 | 42 | 45 | 3 | 6 | 0.5078 |
| p5 vs b2x | S2 | 60 | 41 | 42 | 6 | 7 | 1.0000 |
| p5 vs b2x | S3 | 60 | 41 | 42 | 6 | 7 | 1.0000 |
| p5 vs b2x | S4 | 60 | 27 | 22 | 8 | 3 | 0.2266 |
| p5 vs codex | S1 | 60 | 42 | 49 | 6 | 13 | 0.1671 |
| p5 vs codex | S2 | 60 | 41 | 49 | 6 | 14 | 0.1153 |
| p5 vs codex | S3 | 60 | 41 | 49 | 6 | 14 | 0.1153 |
| p5 vs codex | S4 | 60 | 27 | 27 | 6 | 6 | 1.0000 |
| p5 vs openhands | S1 | 60 | 42 | 27 | 19 | 4 | 0.0026 |
| p5 vs openhands | S2 | 60 | 41 | 25 | 20 | 4 | 0.0015 |
| p5 vs openhands | S3 | 60 | 41 | 25 | 20 | 4 | 0.0015 |
| p5 vs openhands | S4 | 60 | 27 | 16 | 14 | 3 | 0.0127 |
| b2x vs codex | S1 | 60 | 45 | 49 | 4 | 8 | 0.3877 |
| b2x vs codex | S2 | 60 | 42 | 49 | 4 | 11 | 0.1185 |
| b2x vs codex | S3 | 60 | 42 | 49 | 4 | 11 | 0.1185 |
| b2x vs codex | S4 | 60 | 22 | 27 | 4 | 9 | 0.2668 |
| b2x vs openhands | S1 | 60 | 45 | 27 | 21 | 3 | 0.0003 |
| b2x vs openhands | S2 | 60 | 42 | 25 | 21 | 4 | 0.0009 |
| b2x vs openhands | S3 | 60 | 42 | 25 | 21 | 4 | 0.0009 |
| b2x vs openhands | S4 | 60 | 22 | 16 | 11 | 5 | 0.2101 |
| codex vs openhands | S1 | 60 | 49 | 27 | 26 | 4 | 0.0001 |
| codex vs openhands | S2 | 60 | 49 | 25 | 27 | 3 | 0.0000 |
| codex vs openhands | S3 | 60 | 49 | 25 | 27 | 3 | 0.0000 |
| codex vs openhands | S4 | 60 | 27 | 16 | 15 | 4 | 0.0192 |
