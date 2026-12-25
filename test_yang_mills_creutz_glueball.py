"""Unit tests for 4D SU(2) Creutz Ratio chi(2,2) & 0++ Glueball Correlator."""

import unittest

from yang_mills_4d_lattice_mc import Lattice4DSU2
from yang_mills_creutz_glueball import (
    measure_wilson_2x2_and_glueball_slices,
    run_creutz_and_glueball_benchmark,
)


class TestCreutzAndGlueball(unittest.TestCase):
    def test_01_cold_start_wilson_2x2_identity(self):
        lat = Lattice4DSU2(L=2, hot_start=False)
        m = measure_wilson_2x2_and_glueball_slices(lat)
        self.assertAlmostEqual(m["W_1x1"], 1.0, places=12)
        self.assertAlmostEqual(m["W_2x1"], 1.0, places=12)
        self.assertAlmostEqual(m["W_2x2"], 1.0, places=12)
        self.assertEqual(len(m["O_0pp_slices"]), 2)

    def test_02_creutz_ratio_positive_and_glueball_correlator_decays(self):
        report = run_creutz_and_glueball_benchmark(L=3, beta=2.0, therm=12, meas=20)
        self.assertGreater(report["W_1x1"], report["W_2x1"])
        self.assertGreater(report["W_2x1"], report["W_2x2"])
        self.assertIsNotNone(report["creutz_ratio_chi_2x2"])
        self.assertGreater(report["creutz_ratio_chi_2x2"], 0.0)
        self.assertTrue(report["correlator_decays_C1_lt_C0"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
