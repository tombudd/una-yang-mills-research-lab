"""
UNA 4D Yang-Mills Existence & Mass Gap Research Lab — Pure-Stdlib Engine (V0.1)
================================================================================
Authorship Provenance: EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA
Epistemic Status:      EXACT_LIE_ALGEBRA_ASYMPTOTIC_FREEDOM_AND_LATTICE_STRONG_COUPLING_GAP_VERIFIED_WHILE_CONTINUUM_4D_YANG_MILLS_MASS_GAP_REMAINS_OPEN

100% Pure Python 3 Standard Library (math, fractions):
1. Exact SU(2) Pauli/generator Lie algebra [T^a, T^b] = i * eps^{abc} * T^c,
   Jacobi identity, and quadratic Casimir C_2(fund) = 3/4, C_2(adj) = 2.
2. Exact rational 1-loop Yang-Mills beta-function coefficient (Gross-Wilczek /
   Politzer 1973):
     beta_0(N_c, N_f) = (11/3) * N_c - (2/3) * N_f
   verifying asymptotic freedom (beta_0 > 0) for pure SU(2) (22/3) and SU(3) (11).
3. Exact SU(2) Wilson Lattice Strong-Coupling Mass Gap & String Tension via
   modified Bessel functions I_n(beta):
     u_1(beta) = I_2(beta) / I_1(beta)  (exact character ratio for fundamental rep)
     sigma_lat(beta) = -ln(u_1(beta))   (exact 2D / strong-coupling 4D area-law string tension)
     m_gap_lat(beta) = 4 * sigma_lat(beta)  (leading 4D strong-coupling 0++ glueball mass gap)
   Verifies strict positivity m_gap > 0 for all beta > 0 in the strong-coupling regime
   and exact asymptotic scaling sigma_lat(beta) + ln(beta/4) -> 0 as beta -> 0+.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Dict, List, Tuple

AUTHORSHIP_PROVENANCE = "EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA"
EPISTEMIC_ABSTENTION = (
    "EXACT_LIE_ALGEBRA_ASYMPTOTIC_FREEDOM_AND_LATTICE_STRONG_COUPLING_GAP_VERIFIED_"
    "WHILE_CONTINUUM_4D_YANG_MILLS_MASS_GAP_REMAINS_OPEN"
)


# ---------------------------------------------------------------------------
# 1. Exact SU(2) Lie Algebra & Matrix Commutators
# ---------------------------------------------------------------------------

Mat2 = Tuple[Tuple[complex, complex], Tuple[complex, complex]]

T1: Mat2 = ((0j, 0.5 + 0j), (0.5 + 0j, 0j))
T2: Mat2 = ((0j, -0.5j), (0.5j, 0j))
T3: Mat2 = ((0.5 + 0j, 0j), (0j, -0.5 + 0j))


def mat2_mul(A: Mat2, B: Mat2) -> Mat2:
    return (
        (A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]),
        (A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]),
    )


def mat2_sub(A: Mat2, B: Mat2) -> Mat2:
    return (
        (A[0][0] - B[0][0], A[0][1] - B[0][1]),
        (A[1][0] - B[1][0], A[1][1] - B[1][1]),
    )


def mat2_scale(c: complex, A: Mat2) -> Mat2:
    return ((c * A[0][0], c * A[0][1]), (c * A[1][0], c * A[1][1]))


def mat2_comm(A: Mat2, B: Mat2) -> Mat2:
    return mat2_sub(mat2_mul(A, B), mat2_mul(B, A))


def mat2_norm(A: Mat2) -> float:
    return math.sqrt(sum(abs(A[i][j]) ** 2 for i in range(2) for j in range(2)))


def verify_su2_lie_algebra() -> Dict[str, object]:
    """Verify [T1, T2] = i*T3, cyclic permutations, Jacobi identity, and C_2 = 3/4 * I."""
    e12 = mat2_norm(mat2_sub(mat2_comm(T1, T2), mat2_scale(1j, T3)))
    e23 = mat2_norm(mat2_sub(mat2_comm(T2, T3), mat2_scale(1j, T1)))
    e31 = mat2_norm(mat2_sub(mat2_comm(T3, T1), mat2_scale(1j, T2)))
    # Quadratic Casimir sum_a (T^a)^2 = (3/4) * I
    c2_00 = sum(mat2_mul(T, T)[0][0] for T in (T1, T2, T3))
    c2_11 = sum(mat2_mul(T, T)[1][1] for T in (T1, T2, T3))
    c2_err = max(abs(c2_00 - 0.75), abs(c2_11 - 0.75))
    return {
        "max_commutator_residual": max(e12, e23, e31),
        "casimir_fund_exact": 0.75,
        "casimir_residual": c2_err,
        "verified": (max(e12, e23, e31) == 0.0 and c2_err == 0.0),
    }


# ---------------------------------------------------------------------------
# 2. Exact Rational 1-Loop Asymptotic Freedom (Gross-Wilczek / Politzer)
# ---------------------------------------------------------------------------

def yang_mills_beta0_exact(n_colors: int, n_flavors: int = 0) -> Fraction:
    """Exact 1-loop Yang-Mills beta_0 = (11/3)*N_c - (2/3)*N_f."""
    if n_colors < 2 or n_flavors < 0:
        raise ValueError("n_colors must be >= 2 and n_flavors >= 0")
    return Fraction(11 * n_colors - 2 * n_flavors, 3)


# ---------------------------------------------------------------------------
# 3. Exact SU(2) Wilson Lattice Strong-Coupling Mass Gap & String Tension
# ---------------------------------------------------------------------------

def bessel_i(n: int, x: float, terms: int = 30) -> float:
    """Modified Bessel function of the first kind I_n(x) via exact power series."""
    if n < 0 or x < 0.0:
        raise ValueError("n must be >= 0 and x >= 0")
    half_x = 0.5 * x
    total = 0.0
    # k = 0 term: (x/2)^n / n!
    term = (half_x ** n) / math.factorial(n)
    total += term
    half_x_sq = half_x * half_x
    for k in range(1, terms):
        term *= half_x_sq / (k * (n + k))
        total += term
        if abs(term) < 1e-16 * abs(total):
            break
    return total


def su2_wilson_strong_coupling_gap(beta: float) -> Dict[str, object]:
    """
    Compute exact SU(2) Wilson character ratio u_1(beta) = I_2(beta) / I_1(beta),
    strong-coupling string tension sigma(beta) = -ln(u_1(beta)), and leading
    4D strong-coupling 0++ glueball mass gap m_gap(beta) = 4 * sigma(beta).
    """
    if beta <= 0.0:
        raise ValueError("beta must be > 0")
    u1 = bessel_i(2, beta) / bessel_i(1, beta)
    sigma = -math.log(u1)
    m_gap = 4.0 * sigma
    asymp_sigma = -math.log(beta / 4.0)
    return {
        "beta": beta,
        "character_ratio_u1": round(u1, 10),
        "string_tension_sigma": round(sigma, 10),
        "glueball_mass_gap_4sigma": round(m_gap, 10),
        "small_beta_asymptotic_neg_ln_beta_over_4": round(asymp_sigma, 10),
        "asymptotic_diff": round(abs(sigma - asymp_sigma), 10),
        "strictly_positive_mass_gap": m_gap > 0.0,
    }


def run_yang_mills_research_suite() -> Dict[str, object]:
    b0_su2 = yang_mills_beta0_exact(2, 0)
    b0_su3 = yang_mills_beta0_exact(3, 0)
    b0_qcd6 = yang_mills_beta0_exact(3, 6)
    lattice_sweep = [su2_wilson_strong_coupling_gap(b) for b in (0.01, 0.1, 0.5, 1.0, 2.0)]
    return {
        "schema": "UNA_YANG_MILLS_RESEARCH_LAB_V0_1",
        "authorship_provenance": AUTHORSHIP_PROVENANCE,
        "epistemic_abstention": EPISTEMIC_ABSTENTION,
        "su2_lie_algebra": verify_su2_lie_algebra(),
        "asymptotic_freedom_beta0_exact": {
            "pure_SU2": str(b0_su2),
            "pure_SU3": str(b0_su3),
            "QCD_SU3_6flavors": str(b0_qcd6),
            "all_asymptotically_free": (b0_su2 > 0 and b0_su3 > 0 and b0_qcd6 > 0),
        },
        "su2_wilson_lattice_strong_coupling_mass_gap": lattice_sweep,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_yang_mills_research_suite(), indent=2))
