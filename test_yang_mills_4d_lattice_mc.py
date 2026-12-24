"""Unit tests for the 4D SU(2) Lattice Monte Carlo Plaquette & Wilson Loop Simulator."""

import unittest

from yang_mills_4d_lattice_mc import Lattice4DSU2, q_dag, q_mul, run_4d_su2_monte_carlo_benchmark


class TestLattice4DSU2MonteCarlo(unittest.TestCase):
    def test_01_quaternion_su2_unitarity_and_cold_start(self):
        q = (0.5, 0.5, 0.5, 0.5)
        prod = q_mul(q, q_dag(q))
        self.assertAlmostEqual(prod[0], 1.0, places=12)
        self.assertAlmostEqual(prod[1], 0.0, places=12)
        lat = Lattice4DSU2(L=2, hot_start=False)
        m = lat.measure_wilson_loops()
        self.assertAlmostEqual(m["W_1x1"], 1.0, places=12)
        self.assertAlmostEqual(m["W_2x1"], 1.0, places=12)

    def test_02_strong_coupling_and_area_law_decay(self):
        report = run_4d_su2_monte_carlo_benchmark(L=3, therm_sweeps=10, meas_sweeps=10)
        r_strong, r_mid = report["runs"]
        # At beta = 0.5, <P> ~ beta/4 = 0.125 within Monte Carlo statistical noise
        self.assertAlmostEqual(r_strong["avg_plaquette_W_1x1"], 0.125, delta=0.04)
        self.assertTrue(r_strong["area_law_decay_observed"])
        # At beta = 1.8, <P> is substantially larger than at beta = 0.5 and still obeys area law
        self.assertGreater(r_mid["avg_plaquette_W_1x1"], r_strong["avg_plaquette_W_1x1"] + 0.25)
        self.assertTrue(r_mid["area_law_decay_observed"])
        self.assertGreater(r_mid["effective_string_tension_sigma"], 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
