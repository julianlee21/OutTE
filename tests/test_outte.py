from pathlib import Path
import tempfile
import unittest

import numpy as np

from outte_pre import infer_network, transfer_scores
from outte_pre.cli import read_edges, read_observations
from outte_pre.runtime import bundled_jar


class OutTETest(unittest.TestCase):
    def test_known_link_and_joint_redundancy(self):
        x = np.resize([0, 0, 1, 1], 257)
        y = np.roll(x, 1)
        data = np.column_stack([x, y, y])
        one = transfer_scores(data, [(0, 1)])
        two = transfer_scores(data, [(0, 1), (0, 2)])
        self.assertAlmostEqual(one[0, 0], 1.0, delta=1e-4)
        self.assertAlmostEqual(one[1, 1], one[0, 0], places=12)
        np.testing.assert_array_equal(one[:,0], two[:,0])
        np.testing.assert_array_equal(one[[0,2],1], 0.0)

    def test_package_supplies_java(self):
        self.assertTrue(bundled_jar().is_file())

    def test_gaussian_inference_recovers_strong_lagged_link(self):
        rng = np.random.default_rng(32)
        x = rng.normal(size=400)
        y = np.roll(x, 1) + .2*rng.normal(size=len(x))
        result = infer_network(np.column_stack([x, y]))
        self.assertIn((0, 1), result.edges)
        self.assertEqual(result.nonfinite_selected_cte, 0)

    def test_io_and_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            t = d / "series.tsv"
            e = d / "edges.tsv"
            t.write_text("A\tB\n0\t1\n1\t0\n")
            e.write_text("source\ttarget\nA\tB\n")
            labels, data = read_observations(t)
            self.assertEqual(labels, ["A","B"])
            self.assertEqual(read_edges(e, labels), ((0,1),))
            with self.assertRaises(ValueError):
                transfer_scores(data,[(0,0)])
            t.write_text("X,X\n1,2\n3,4\n")
            with self.assertRaises(ValueError):
                read_observations(t)
