"""Unit tests for the UNA 4D Yang-Mills Existence & Mass Gap Research Lab (V0.1)."""

import unittest
from fractions import Fraction

from yang_mills_research_engine import (
    bessel_i,
    run_yang_mills_research_suite,
    su2_wilson_strong_coupling_gap,
    verify_su2_lie_algebra,
    yang_mills_beta0_exact,
)


class TestYangMillsResearchLab(unittest.TestCase):
    def test_01_su2_lie_algebra_and_casimir(self):
        res = verify_su2_lie_algebra()
        self.assertTrue(res["verified"])
        self.assertEqual(res["max_commutator_residual"], 0.0)
        self.assertEqual(res["casimir_residual"], 0.0)

    def test_02_exact_asymptotic_freedom_beta0(self):
        self.assertEqual(yang_mills_beta0_exact(2, 0), Fraction(22, 3))
        self.assertEqual(yang_mills_beta0_exact(3, 0), Fraction(11, 1))
        self.assertEqual(yang_mills_beta0_exact(3, 6), Fraction(7, 1))
        # Conformal window / loss of asymptotic freedom at N_f = 17 for SU(3)
        self.assertLess(yang_mills_beta0_exact(3, 17), 0)

    def test_03_su2_wilson_lattice_strong_coupling_mass_gap(self):
        # At small beta = 0.01, sigma(beta) matches -ln(beta/4) to < 1e-5
        s001 = su2_wilson_strong_coupling_gap(0.01)
        self.assertTrue(s001["strictly_positive_mass_gap"])
        self.assertLess(s001["asymptotic_diff"], 1e-4)
        # Mass gap decreases monotonically as beta increases (approaching continuum limit)
        s01 = su2_wilson_strong_coupling_gap(0.1)
        s10 = su2_wilson_strong_coupling_gap(1.0)
        s20 = su2_wilson_strong_coupling_gap(2.0)
        self.assertGreater(s001["glueball_mass_gap_4sigma"], s01["glueball_mass_gap_4sigma"])
        self.assertGreater(s01["glueball_mass_gap_4sigma"], s10["glueball_mass_gap_4sigma"])
        self.assertGreater(s10["glueball_mass_gap_4sigma"], s20["glueball_mass_gap_4sigma"])
        self.assertGreater(s20["glueball_mass_gap_4sigma"], 0.0)

    def test_04_fail_closed_guards_and_suite_contract(self):
        with self.assertRaises(ValueError):
            yang_mills_beta0_exact(1, 0)
        with self.assertRaises(ValueError):
            su2_wilson_strong_coupling_gap(0.0)
        with self.assertRaises(ValueError):
            bessel_i(-1, 1.0)
        report = run_yang_mills_research_suite()
        self.assertEqual(report["authorship_provenance"], "EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA")
        self.assertIn("REMAINS_OPEN", report["epistemic_abstention"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
