"""Unit tests for 4D SU(3) QCD Lattice & Polyakov Loop Confinement Verifier."""

import random
import unittest

from yang_mills_4d_su3_lattice import (
    ID3,
    Lattice4DSU3,
    m3_dag,
    m3_det,
    m3_mul,
    random_su3,
    run_4d_su3_qcd_benchmark,
)


class TestLattice4DSU3QCD(unittest.TestCase):
    def test_01_su3_unitarity_and_unit_determinant(self):
        rng = random.Random(42)
        U = random_su3(rng)
        self.assertAlmostEqual(abs(m3_det(U) - 1.0), 0.0, places=13)
        P = m3_mul(m3_dag(U), U)
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(abs(P[i][j] - ID3[i][j]), 0.0, places=13)

    def test_02_cold_start_plaquette_and_polyakov_identity(self):
        lat = Lattice4DSU3(L=2, hot_start=False)
        m = lat.measure_plaquette_and_polyakov()
        self.assertAlmostEqual(m["avg_plaquette"], 1.0, places=13)
        self.assertAlmostEqual(m["avg_abs_polyakov"], 1.0, places=13)

    def test_03_su3_strong_vs_weak_coupling_plaquette_and_polyakov(self):
        rep = run_4d_su3_qcd_benchmark(L=2, therm=35, meas=15)
        r_strong, r_weak = rep["runs"]
        # At beta = 1.0, <P> ~ beta/18 = 0.0556
        self.assertAlmostEqual(r_strong["avg_plaquette_su3"], 1.0 / 18.0, delta=0.06)
        # At beta = 6.0 (canonical QCD scaling window), <P> rises sharply and Polyakov loop rises
        self.assertGreater(r_weak["avg_plaquette_su3"], r_strong["avg_plaquette_su3"] + 0.45)
        self.assertGreater(r_weak["avg_abs_polyakov_loop"], r_strong["avg_abs_polyakov_loop"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
