"""Unit tests for 4D SU(3) Wilson Loops & Static Quark Potential V(R)."""

import unittest

from yang_mills_4d_su3_lattice import Lattice4DSU3
from yang_mills_su3_wilson_potential import (
    measure_su3_wilson_loop,
    run_su3_wilson_potential_benchmark,
)


class TestSU3WilsonPotential(unittest.TestCase):
    def test_01_cold_start_all_wilson_loops_unity(self):
        lat = Lattice4DSU3(L=3, hot_start=False)
        for R, T in ((1, 1), (1, 2), (2, 1), (2, 2)):
            self.assertAlmostEqual(measure_su3_wilson_loop(lat, R, T), 1.0, places=13)

    def test_02_confined_area_law_hierarchy_and_positive_potential(self):
        rep = run_su3_wilson_potential_benchmark(L=3, beta=3.0, therm=8, meas=6)
        self.assertTrue(rep["area_law_hierarchy_holds"])
        self.assertGreater(rep["static_potential_V_1"], 0.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
