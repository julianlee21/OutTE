"""Exercise IDTxl's full sequential test with a non-self-inverse permutation."""
from types import SimpleNamespace
import unittest

import numpy as np
from idtxl import stats


class AnalyticFixture:
    def is_analytic_null_estimator(self):
        return True

    def estimate_surrogates_analytic(self, n_perm, var1, **_):
        observed = np.full(n_perm, (0.15, 0.25, 0.12)[int(var1[0, 0])])
        if var1[0, 0] == 1:
            observed[:5] = 0.35
        if var1[0, 0] == 2:
            observed[:100] = 0.22
        return observed

    def estimate_parallel(self, **_):
        return np.array([0.10, 0.30, 0.20])


class SequentialTest(unittest.TestCase):
    def test_restores_significance_and_p_values_to_original_sources(self):
        candidates = [(i, 0) for i in range(3)]
        data = SimpleNamespace(
            data_type=float,
            n_realisations=lambda _: 4,
            get_realisations=lambda _, pairs: (np.full((4, 1), pairs[0][0]), None),
        )
        setup = SimpleNamespace(
            settings={"n_perm_max_seq": 500, "permute_in_time": True, "verbose": False},
            current_value=(3, 1),
            selected_vars_sources=candidates,
            selected_vars_full=candidates,
            _current_value_realisations=np.zeros((4, 1)),
            _cmi_estimator=AnalyticFixture(),
            _separate_realisations=lambda _, c: (np.zeros((4, 2)), np.full((4, 1), c[0])),
        )
        mask, p, te = stats.max_statistic_sequential(setup, data)
        np.testing.assert_array_equal(mask, [False, True, False])
        np.testing.assert_array_equal(p, [1.0, 0.01, 0.20])
        np.testing.assert_array_equal(te, [0.10, 0.30, 0.20])
