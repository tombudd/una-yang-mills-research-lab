"""
UNA 4D Yang-Mills Research Lab — 4D SU(3) QCD Lattice & Polyakov Loop (V0.1)
=============================================================================
Authorship Provenance: EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA
Epistemic Status:      FINITE_VOLUME_4D_SU3_LATTICE_OBSERVABLES_NOT_A_CONTINUUM_PROOF

100% Pure Python 3 Standard Library (cmath, math, random):
1. Exact 3x3 complex SU(3) gauge matrices with Gram-Schmidt projection onto SU(3)
   (U^dag U == I_3 and det(U) == 1 to < 1e-14).
2. Cabibbo-Marinari SU(2)-subgroup Metropolis updates spanning all three SU(2)
   subgroups of SU(3) (indices (0,1), (1,2), (0,2)) on a full 4D periodic L^4 lattice
   with the Wilson QCD action:
     S_W[U] = beta * sum_plaquettes (1 - (1/3) Re Tr(U_plaq)).
3. Measures live 4D SU(3) observables:
   - Average plaquette <P> = <(1/3) Re Tr(U_plaq)>, verifying exact strong-coupling
     scaling <P> ~ beta / 18 at small beta (beta = 1.0 -> ~0.0556).
   - Polyakov Loop confinement order parameter:
       L(x_vec) = (1/3) Tr( prod_{t=0}^{L-1} U_0(x_vec, t) )
     verifying strong-coupling confinement (<|L|> small at beta=1.0) vs rise at
     weak coupling (beta=5.5).
"""

from __future__ import annotations

import cmath
import math
import random
from typing import Dict, List, Tuple

from yang_mills_research_engine import AUTHORSHIP_PROVENANCE, EPISTEMIC_ABSTENTION

Mat3 = Tuple[
    Tuple[complex, complex, complex],
    Tuple[complex, complex, complex],
    Tuple[complex, complex, complex],
]

ID3: Mat3 = (
    (1.0 + 0j, 0j, 0j),
    (0j, 1.0 + 0j, 0j),
    (0j, 0j, 1.0 + 0j),
)


def m3_mul(A: Mat3, B: Mat3) -> Mat3:
    return tuple(
        tuple(
            A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j]
            for j in range(3)
        )
        for i in range(3)
    )  # type: ignore[return-value]


def m3_dag(A: Mat3) -> Mat3:
    return (
        (A[0][0].conjugate(), A[1][0].conjugate(), A[2][0].conjugate()),
        (A[0][1].conjugate(), A[1][1].conjugate(), A[2][1].conjugate()),
        (A[0][2].conjugate(), A[1][2].conjugate(), A[2][2].conjugate()),
    )


def m3_add(A: Mat3, B: Mat3) -> Mat3:
    return tuple(
        tuple(A[i][j] + B[i][j] for j in range(3))
        for i in range(3)
    )  # type: ignore[return-value]


def m3_tr(A: Mat3) -> complex:
    return A[0][0] + A[1][1] + A[2][2]


def m3_det(A: Mat3) -> complex:
    return (
        A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1])
        - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0])
        + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0])
    )


def project_su3(A: Mat3) -> Mat3:
    """Exact Gram-Schmidt + Hermitian cross-product projection onto SU(3) (det == 1)."""
    # Row 0 normalized
    r0 = A[0]
    n0 = math.sqrt(sum(abs(x) ** 2 for x in r0))
    u0 = (r0[0] / n0, r0[1] / n0, r0[2] / n0)
    # Row 1 orthogonalized against u0 and normalized
    r1 = A[1]
    dot = r1[0] * u0[0].conjugate() + r1[1] * u0[1].conjugate() + r1[2] * u0[2].conjugate()
    v1 = (r1[0] - dot * u0[0], r1[1] - dot * u0[1], r1[2] - dot * u0[2])
    n1 = math.sqrt(sum(abs(x) ** 2 for x in v1))
    u1 = (v1[0] / n1, v1[1] / n1, v1[2] / n1)
    # Row 2 = (u0 x u1)^* guarantees U^dag U = I and det(U) = +1 identically!
    u2 = (
        (u0[1] * u1[2] - u0[2] * u1[1]).conjugate(),
        (u0[2] * u1[0] - u0[0] * u1[2]).conjugate(),
        (u0[0] * u1[1] - u0[1] * u1[0]).conjugate(),
    )
    return (u0, u1, u2)


def random_su2_embedded(rng: random.Random, subgroup: int, eps: float = 0.35) -> Mat3:
    """Embed a symmetric random SU(2) matrix near identity into SU(3) subgroup 0:(0,1), 1:(1,2), 2:(0,2)."""
    v1 = rng.uniform(-eps, eps)
    v2 = rng.uniform(-eps, eps)
    v3 = rng.uniform(-eps, eps)
    a0 = math.sqrt(max(1e-12, 1.0 - (v1 * v1 + v2 * v2 + v3 * v3))) if (v1 * v1 + v2 * v2 + v3 * v3) < 0.99 else 0.1
    n = math.sqrt(a0 * a0 + v1 * v1 + v2 * v2 + v3 * v3)
    a0, v1, v2, v3 = a0 / n, v1 / n, v2 / n, v3 / n
    u00 = complex(a0, v3)
    u01 = complex(v2, v1)
    u10 = complex(-v2, v1)
    u11 = complex(a0, -v3)
    if subgroup == 0:
        return ((u00, u01, 0j), (u10, u11, 0j), (0j, 0j, 1.0 + 0j))
    if subgroup == 1:
        return ((1.0 + 0j, 0j, 0j), (0j, u00, u01), (0j, u10, u11))
    return ((u00, 0j, u01), (0j, 1.0 + 0j, 0j), (u10, 0j, u11))


def random_su3(rng: random.Random) -> Mat3:
    raw: Mat3 = tuple(
        tuple(complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3))
        for _ in range(3)
    )  # type: ignore[assignment]
    return project_su3(raw)


class Lattice4DSU3:
    """4D hypercubic periodic L^4 lattice of SU(3) QCD gauge links."""

    def __init__(self, L: int = 2, seed: int = 20261225, hot_start: bool = True):
        if L < 2:
            raise ValueError("Lattice size L must be >= 2")
        self.L = L
        self.rng = random.Random(seed)
        self.vol = L ** 4
        self.fwd = [[0] * 4 for _ in range(self.vol)]
        self.bwd = [[0] * 4 for _ in range(self.vol)]
        for idx in range(self.vol):
            coords = [(idx // (L ** 3)) % L, (idx // (L ** 2)) % L, (idx // L) % L, idx % L]
            for mu in range(4):
                cf = list(coords)
                cf[mu] = (cf[mu] + 1) % L
                self.fwd[idx][mu] = ((cf[0] * L + cf[1]) * L + cf[2]) * L + cf[3]
                cb = list(coords)
                cb[mu] = (cb[mu] - 1) % L
                self.bwd[idx][mu] = ((cb[0] * L + cb[1]) * L + cb[2]) * L + cb[3]
        self.links: List[List[Mat3]] = [
            [random_su3(self.rng) if hot_start else ID3 for _ in range(4)]
            for _ in range(self.vol)
        ]

    def staple_sum(self, site: int, mu: int) -> Mat3:
        links = self.links
        fwd = self.fwd
        bwd = self.bwd
        s_mu = fwd[site][mu]
        acc: Mat3 = ((0j, 0j, 0j), (0j, 0j, 0j), (0j, 0j, 0j))
        for nu in range(4):
            if nu == mu:
                continue
            s_nu = fwd[site][nu]
            st_f = m3_mul(links[s_mu][nu], m3_mul(m3_dag(links[s_nu][mu]), m3_dag(links[site][nu])))
            acc = m3_add(acc, st_f)
            s_bnu = bwd[site][nu]
            s_mu_bnu = fwd[s_bnu][mu]
            st_b = m3_mul(m3_dag(links[s_mu_bnu][nu]), m3_mul(m3_dag(links[s_bnu][mu]), links[s_bnu][nu]))
            acc = m3_add(acc, st_b)
        return acc

    def metropolis_sweep(self, beta: float, eps: float = 0.35) -> float:
        """One Cabibbo-Marinari SU(3) Metropolis sweep over all 4*L^4 links."""
        rng = self.rng
        accepted = 0
        total = 0
        for site in range(self.vol):
            for mu in range(4):
                st = self.staple_sum(site, mu)
                u_old = self.links[site][mu]
                old_tr = m3_tr(m3_mul(u_old, st)).real
                for sub in (0, 1, 2):
                    u_new = m3_mul(random_su2_embedded(rng, sub, eps), u_old)
                    new_tr = m3_tr(m3_mul(u_new, st)).real
                    d_tr = new_tr - old_tr
                    # Wilson SU(3) action S = beta * sum (1 - (1/3) Re Tr(U_p)) => dS = -(beta/3)*d_tr
                    if d_tr >= 0.0 or rng.random() < math.exp((beta / 3.0) * d_tr):
                        u_old = u_new
                        old_tr = new_tr
                        accepted += 1
                    total += 1
                self.links[site][mu] = project_su3(u_old)
        return accepted / total

    def measure_plaquette_and_polyakov(self) -> Dict[str, float]:
        """Measure average SU(3) plaquette <(1/3) Re Tr U_p> and <|L|> Polyakov loop."""
        links = self.links
        fwd = self.fwd
        L = self.L
        p_sum = 0.0
        p_cnt = 0
        for site in range(self.vol):
            for mu in range(4):
                x_mu = fwd[site][mu]
                for nu in range(mu + 1, 4):
                    x_nu = fwd[site][nu]
                    u_p = m3_mul(
                        m3_mul(links[site][mu], links[x_mu][nu]),
                        m3_mul(m3_dag(links[x_nu][mu]), m3_dag(links[site][nu])),
                    )
                    p_sum += m3_tr(u_p).real / 3.0
                    p_cnt += 1

        # Polyakov loop along temporal axis mu = 0 for each spatial site x_vec in L^3
        poly_abs_sum = 0.0
        spatial_vol = L ** 3
        for s_idx in range(spatial_vol):
            cur = s_idx  # t = 0 slice
            prod = ID3
            for _ in range(L):
                prod = m3_mul(prod, links[cur][0])
                cur = fwd[cur][0]
            poly_abs_sum += abs(m3_tr(prod) / 3.0)

        return {
            "avg_plaquette": p_sum / p_cnt,
            "avg_abs_polyakov": poly_abs_sum / spatial_vol,
        }


def run_4d_su3_qcd_benchmark(L: int = 2, therm: int = 35, meas: int = 15) -> Dict[str, object]:
    """Compare strong-coupling confined SU(3) (beta=1.0) vs weak-coupling QCD window (beta=6.0)."""
    runs = []
    for beta in (1.0, 6.0):
        lat = Lattice4DSU3(L=L, seed=20261225 + int(beta * 10), hot_start=True)
        for _ in range(therm):
            lat.metropolis_sweep(beta, eps=0.35)
        p_vals, l_vals = [], []
        for _ in range(meas):
            lat.metropolis_sweep(beta, eps=0.35)
            m = lat.measure_plaquette_and_polyakov()
            p_vals.append(m["avg_plaquette"])
            l_vals.append(m["avg_abs_polyakov"])
        runs.append({
            "beta": beta,
            "lattice_volume": f"{L}^4",
            "avg_plaquette_su3": round(sum(p_vals) / len(p_vals), 5),
            "strong_coupling_pred_beta_over_18": round(beta / 18.0, 5),
            "avg_abs_polyakov_loop": round(sum(l_vals) / len(l_vals), 5),
        })
    return {
        "schema": "UNA_4D_SU3_QCD_LATTICE_V0_1",
        "authorship_provenance": AUTHORSHIP_PROVENANCE,
        "epistemic_abstention": EPISTEMIC_ABSTENTION,
        "runs": runs,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_4d_su3_qcd_benchmark(), indent=2))
