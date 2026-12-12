"""Statistics helpers of scripts/analyze.py: exact McNemar, sign test, Holm, claim score, bootstrap, MDE."""
import importlib.util
import os

import pandas as pd
import pytest
from scipy.stats import binomtest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("analyze", os.path.join(REPO, "scripts", "analyze.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


def test_known_answer_tests():
    assert F.mcnemar_exact_p(7, 1) == pytest.approx(0.0703125)
    assert F.mcnemar_exact_p(0, 0) == 1.0
    assert F.sign_test_p(6, 0) == pytest.approx(0.03125)
    assert F.sign_test_p(1, 5) == pytest.approx(binomtest(1, 6, 0.5).pvalue)
    assert F.sign_test_p(0, 0) == 1.0 and F.sign_test_p(3, 3) == 1.0
    assert F.holm([0.01, 0.04]) == pytest.approx([0.02, 0.04])
    assert F.holm([0.04, 0.01]) == pytest.approx([0.04, 0.02])      # input order preserved
    assert F.holm([0.03, 0.04]) == pytest.approx([0.06, 0.06])      # step-down is monotone: max(0.06, 0.04)
    assert F.holm([0.9, 0.8]) == pytest.approx([1.0, 1.0])          # capped at 1


def test_claim_score():
    assert list(F.claim_score([1, 1, 0, 0], [1, 0, 1, 0])) == [1, -1, 0, 0]


def test_bootstrap_ci_contains_mean_and_is_deterministic():
    d = [2, 2, 2, 2, 1, 0, 0, 0, 0, 0, -2]
    mean, lo, hi = F.paired_bootstrap_ci(d)
    assert mean == pytest.approx(sum(d) / len(d)) and lo <= mean <= hi and lo < hi
    assert F.paired_bootstrap_ci(d) == (mean, lo, hi)                    # seed 0 each call
    e = [0.1 * i * (-1) ** i for i in range(15)]                         # continuous: seeds give different CIs
    assert F.paired_bootstrap_ci(e, seed=1) != F.paired_bootstrap_ci(e, seed=2)
    assert F.paired_bootstrap_ci([1, 1, 1]) == (1.0, 1.0, 1.0)           # degenerate: zero-width CI
    assert all(pd.isna(v) for v in F.paired_bootstrap_ci([]))


def test_mde_properties():
    # power at zero effect is the type-I error (<= alpha); at delta = q (all discordant favour a) it is high
    assert F.mcnemar_power(40, 0.3, 0.0) <= 0.05
    assert F.mcnemar_power(40, 0.3, 0.3) > 0.9
    mde = F.mde_mcnemar(40, 0.3)
    assert 0.1 < mde < 0.3 and F.mcnemar_power(40, 0.3, mde) >= 0.8
    assert F.mcnemar_power(40, 0.3, mde - 0.01) < 0.85
    assert F.mde_mcnemar(40, 0.5) > mde                  # more discordance, larger absolute effect needed
    assert pd.isna(F.mde_mcnemar(10, 0.5))               # n = 10 cannot reach 80% (max b=5,c=0 -> p = 0.0625)
    assert pd.isna(F.mde_mcnemar(40, 0.0)) and pd.isna(F.mde_mcnemar(0, 0.3))
