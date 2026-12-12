# Secondary comparisons (descriptive, no multiplicity adjustment)

S4 target bug fixed, same tasks for every config. Exact two-sided McNemar on the discordant counts; the CI is a project-clustered bootstrap of the S4 rate difference (10,000 resamples of projects, seed 0).

| pair (a vs b) | n tasks | projects | only a | only b | S4 rate a vs b | a - b | 95% CI | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prompt2own vs codex | 60 | 44 | 6 | 6 | 0.45 vs 0.45 | +0.000 | [-0.113, +0.113] | 1.0000 |
| prompt2own vs openhands | 60 | 44 | 14 | 3 | 0.45 vs 0.27 | +0.183 | [+0.034, +0.333] | 0.0127 |
| claude-code vs codex | 60 | 44 | 4 | 9 | 0.37 vs 0.45 | -0.083 | [-0.200, +0.032] | 0.2668 |
| claude-code vs openhands | 60 | 44 | 11 | 5 | 0.37 vs 0.27 | +0.100 | [-0.050, +0.246] | 0.2101 |
