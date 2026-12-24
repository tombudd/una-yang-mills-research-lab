"""Unit tests for Yang-Mills OS Reflection Positivity, Peter-Weyl Spectrum & 2-Loop Scaling."""

import unittest
from fractions import Fraction

from yang_mills_os_transfer_matrix import (
    asymptotic_scaling_a_lambda,
    run_yang_mills_os_suite,
    su2_peter_weyl_transfer_spectrum,
    yang_mills_two_loop_beta_exact,
)


class TestYangMillsOSTransferMatrix(unittest.TestCase):
    def test_01_two_loop_beta_exact_caswell_jones(self):
        su2 = yang_mills_two_loop_beta_exact(2)
        self.assertEqual(su2["beta_0"], Fraction(22, 3))
        self.assertEqual(su2["beta_1"], Fraction(136, 3))
        su3 = yang_mills_two_loop_beta_exact(3)
        self.assertEqual(su3["beta_0"], Fraction(11, 1))
        self.assertEqual(su3["beta_1"], Fraction(102, 1))

    def test_02_os_reflection_positivity_and_spectral_hierarchy(self):
        for b in (0.1, 0.5, 1.5, 2.5):
            spec = su2_peter_weyl_transfer_spectrum(b, max_two_j=6)
            self.assertTrue(spec["os_reflection_positivity_holds"])
            self.assertTrue(spec["strict_spectral_hierarchy_holds"])
            self.assertGreater(spec["fundamental_gap_j_half"], 0.0)
            self.assertGreater(spec["adjoint_gap_j_1"], spec["fundamental_gap_j_half"])

    def test_03_continuum_limit_exponential_suppression(self):
        # As beta increases (g^2 -> 0), lattice spacing a * Lambda_L shrinks exponentially toward 0
        s20 = asymptotic_scaling_a_lambda(2.0, n_colors=2)
        s25 = asymptotic_scaling_a_lambda(2.5, n_colors=2)
        s30 = asymptotic_scaling_a_lambda(3.0, n_colors=2)
        self.assertGreater(s20, s25)
        self.assertGreater(s25, s30)
        self.assertGreater(s30, 0.0)

    def test_04_fail_closed_guards_and_suite_contract(self):
        with self.assertRaises(ValueError):
            yang_mills_two_loop_beta_exact(1)
        with self.assertRaises(ValueError):
            su2_peter_weyl_transfer_spectrum(0.0)
        report = run_yang_mills_os_suite()
        self.assertIn("REMAINS_OPEN", report["epistemic_abstention"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
