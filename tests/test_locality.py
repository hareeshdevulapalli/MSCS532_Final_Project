"""
Correctness tests: every optimized version must compute exactly what the
baseline computes.  A faster wrong answer is not an optimization.

    python3 -m unittest -v tests.test_locality
"""

import math
import unittest

import numpy as np

from locality import layouts, patterns


class LayoutTests(unittest.TestCase):
    N = 2_000

    def setUp(self):
        self.state = layouts.make_state(self.N, seed=1)
        s = self.state
        self.ke = 0.5 * float(np.sum(s["m"] * (s["vx"] ** 2 + s["vy"] ** 2 + s["vz"] ** 2)))
        self.mass = float(np.sum(s["m"]))

    def each_layout(self):
        for key, make in layouts.ALL_LAYOUTS.items():
            yield key, make(self.state)

    def test_kinetic_energy_matches(self):
        for key, lay in self.each_layout():
            with self.subTest(layout=key):
                self.assertTrue(math.isclose(lay.kinetic_energy(), self.ke, rel_tol=1e-12))

    def test_total_mass_matches(self):
        for key, lay in self.each_layout():
            with self.subTest(layout=key):
                self.assertTrue(math.isclose(lay.total_mass(), self.mass, rel_tol=1e-12))

    def test_step_moves_every_particle_identically(self):
        s, dt = self.state, 0.01
        expected = np.column_stack((s["x"] + s["vx"] * dt, s["y"] + s["vy"] * dt, s["z"] + s["vz"] * dt))
        for key, lay in self.each_layout():
            with self.subTest(layout=key):
                lay.step(dt)
                np.testing.assert_allclose(lay.positions(), expected, rtol=0, atol=1e-15)

    def test_shuffled_list_visits_every_particle_once(self):
        lay = layouts.LinkedParticles(self.state, shuffled=True)
        self.assertEqual(sorted(lay.order), list(range(self.N)))
        self.assertNotEqual(lay.order, list(range(self.N)))
        count, node = 0, lay.head
        while node is not None:
            count, node = count + 1, node.next
        self.assertEqual(count, self.N)

    def test_initial_state_is_reproducible(self):
        a, b = layouts.make_state(100, seed=9), layouts.make_state(100, seed=9)
        for f in layouts.FIELDS:
            np.testing.assert_array_equal(a[f], b[f])

    def test_aos_record_size(self):
        self.assertEqual(layouts.PARTICLE_DTYPE.itemsize, 56)


class PatternTests(unittest.TestCase):
    def test_strided_sum(self):
        a = np.arange(100, dtype=np.float64)
        self.assertEqual(patterns.strided_sum(a, 1), a.sum())
        self.assertEqual(patterns.strided_sum(a, 10), sum(range(0, 100, 10)))

    def test_gather_sum_is_order_independent(self):
        a = np.random.default_rng(0).random(4096)
        perm = np.random.default_rng(1).permutation(4096)
        self.assertAlmostEqual(patterns.gather_sum(a, perm), a.sum(), places=9)

    def test_row_and_column_sums_agree(self):
        m = np.random.default_rng(2).random((97, 61))
        self.assertAlmostEqual(patterns.row_sum(m), m.sum(), places=9)
        self.assertAlmostEqual(patterns.col_sum(m), m.sum(), places=9)

    def test_transposes(self):
        a = np.random.default_rng(3).random((130, 75))   # not a multiple of any tile
        expected = a.T
        np.testing.assert_array_equal(patterns.transpose_naive(a, np.empty((75, 130))), expected)
        for tile in (1, 7, 16, 64, 500):
            with self.subTest(tile=tile):
                np.testing.assert_array_equal(
                    patterns.transpose_blocked(a, np.empty((75, 130)), tile), expected)

    def test_lattice_is_symmetric_with_six_neighbors(self):
        n = 5
        nbr = patterns.lattice_neighbors(n)
        self.assertEqual(nbr.shape, (n ** 3, 6))
        edges = {(i, int(j)) for i in range(n ** 3) for j in nbr[i]}
        self.assertTrue(all((j, i) in edges for i, j in edges))
        self.assertTrue(all(len(set(row)) == 6 for row in nbr.tolist()))

    def test_morton_order_is_a_permutation(self):
        order = patterns.morton_order(8)
        self.assertEqual(sorted(order.tolist()), list(range(512)))
        self.assertEqual(order[0], 0)

    def test_renumbering_preserves_the_result(self):
        n = 6
        nbr = patterns.lattice_neighbors(n)
        x = np.random.default_rng(4).random(n ** 3)
        y = patterns.laplacian(nbr, x)
        for order in (np.random.default_rng(5).permutation(n ** 3), patterns.morton_order(n)):
            new_nbr, new_x, inv = patterns.renumber(nbr, x, order)
            np.testing.assert_allclose(patterns.laplacian(new_nbr, new_x)[inv], y, atol=1e-12)

    def test_laplacian_of_constant_is_zero(self):
        nbr = patterns.lattice_neighbors(4)
        np.testing.assert_allclose(patterns.laplacian(nbr, np.full(64, 3.0)), 0.0, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
