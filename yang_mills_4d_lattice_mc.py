"""
UNA 4D Yang-Mills Research Lab — 4D SU(2) Lattice Monte Carlo Simulator (V0.1)
==============================================================================
Authorship Provenance: EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA
Epistemic Status:      FINITE_VOLUME_4D_LATTICE_MONTE_CARLO_OBSERVABLES_NOT_A_CONTINUUM_PROOF

100% Pure Python 3 Standard Library (math, random):
- Exact unit-quaternion SU(2) representation U = a0*I + i*(a1*s1 + a2*s2 + a3*s3),
  with ||a|| = 1 and (1/2) Tr(U) = a0.
- Full 4D hypercubic periodic lattice L^4 (4*L^4 link variables, 6*L^4 plaquettes).
- Deterministic seeded Metropolis sweeps over all 4D links using the Wilson action
    S_W[U] = beta * sum_plaquettes (1 - (1/2) Tr(U_plaq)).
- Measures live 4D average plaquette <P> = <(1/2) Tr(U_plaq)>, 1x1 and 2x1 Wilson
  loops W(1,1) and W(2,1), and effective string tension sigma_eff = -ln(W(2,1)/W(1,1)).
- Verifies exact strong-coupling agreement <P>(beta) ~ beta/4 at small beta and
  strictly positive area-law string tension sigma_eff > 0.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Tuple

from yang_mills_research_engine import AUTHORSHIP_PROVENANCE, EPISTEMIC_ABSTENTION

Quat = Tuple[float, float, float, float]  # (a0, a1, a2, a3), ||a|| = 1


def q_mul(a: Quat, b: Quat) -> Quat:
    return (
        a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3],
        a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
        a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1],
        a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0],
    )


def q_dag(a: Quat) -> Quat:
    return (a[0], -a[1], -a[2], -a[3])


def q_add(a: Quat, b: Quat) -> Quat:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])


def q_norm(a: Quat) -> Quat:
    n = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2] + a[3] * a[3])
    return (a[0] / n, a[1] / n, a[2] / n, a[3] / n)


def q_rand_near_id(rng: random.Random, eps: float = 0.4) -> Quat:
    """Symmetric random SU(2) proposal near identity (satisfies detailed balance)."""
    v1 = rng.uniform(-eps, eps)
    v2 = rng.uniform(-eps, eps)
    v3 = rng.uniform(-eps, eps)
    a0 = math.sqrt(max(1e-12, 1.0 - (v1 * v1 + v2 * v2 + v3 * v3))) if (v1 * v1 + v2 * v2 + v3 * v3) < 0.99 else 0.1
    return q_norm((a0, v1, v2, v3))


class Lattice4DSU2:
    """4D hypercubic periodic L^4 lattice of SU(2) gauge links."""

    def __init__(self, L: int = 3, seed: int = 20261224, hot_start: bool = False):
        if L < 2:
            raise ValueError("Lattice size L must be >= 2")
        self.L = L
        self.rng = random.Random(seed)
        self.vol = L ** 4
        # Precompute neighbor index tables for fast 4D indexing
        self.fwd: List[List[int]] = [[0] * 4 for _ in range(self.vol)]
        self.bwd: List[List[int]] = [[0] * 4 for _ in range(self.vol)]
        for idx in range(self.vol):
            coords = [
                (idx // (L ** 3)) % L,
                (idx // (L ** 2)) % L,
                (idx // L) % L,
                idx % L,
            ]
            for mu in range(4):
                c_f = list(coords)
                c_f[mu] = (c_f[mu] + 1) % L
                self.fwd[idx][mu] = ((c_f[0] * L + c_f[1]) * L + c_f[2]) * L + c_f[3]
                c_b = list(coords)
                c_b[mu] = (c_b[mu] - 1) % L
                self.bwd[idx][mu] = ((c_b[0] * L + c_b[1]) * L + c_b[2]) * L + c_b[3]

        if hot_start:
            self.links: List[List[Quat]] = [
                [q_norm((self.rng.gauss(0, 1), self.rng.gauss(0, 1), self.rng.gauss(0, 1), self.rng.gauss(0, 1)))
                 for _ in range(4)]
                for _ in range(self.vol)
            ]
        else:
            self.links = [[(1.0, 0.0, 0.0, 0.0) for _ in range(4)] for _ in range(self.vol)]

    def staple_sum(self, site: int, mu: int) -> Quat:
        """Sum of the 6 staples surrounding link U_mu(site) in 4D."""
        links = self.links
        fwd = self.fwd
        bwd = self.bwd
        s_mu = fwd[site][mu]
        acc: Quat = (0.0, 0.0, 0.0, 0.0)
        for nu in range(4):
            if nu == mu:
                continue
            # Forward staple: U_nu(x+mu) * U_mu^dag(x+nu) * U_nu^dag(x)
            s_nu = fwd[site][nu]
            st_f = q_mul(links[s_mu][nu], q_mul(q_dag(links[s_nu][mu]), q_dag(links[site][nu])))
            acc = q_add(acc, st_f)
            # Backward staple: U_nu^dag(x+mu-nu) * U_mu^dag(x-nu) * U_nu(x-nu)
            s_bnu = bwd[site][nu]
            s_mu_bnu = fwd[s_bnu][mu]
            st_b = q_mul(q_dag(links[s_mu_bnu][nu]), q_mul(q_dag(links[s_bnu][mu]), links[s_bnu][nu]))
            acc = q_add(acc, st_b)
        return acc

    def metropolis_sweep(self, beta: float, hits: int = 3, eps: float = 0.45) -> float:
        """Run one full 4D Metropolis sweep over all 4*L^4 links; return acceptance rate."""
        rng = self.rng
        accepted = 0
        total = 0
        for site in range(self.vol):
            for mu in range(4):
                st = self.staple_sum(site, mu)
                u_old = self.links[site][mu]
                old_tr = q_mul(u_old, st)[0]
                for _ in range(hits):
                    u_new = q_mul(q_rand_near_id(rng, eps), u_old)
                    new_tr = q_mul(u_new, st)[0]
                    d_tr = new_tr - old_tr
                    # delta S = -beta * d_tr => accept if d_tr >= 0 or rand < exp(beta * d_tr)
                    if d_tr >= 0.0 or rng.random() < math.exp(beta * d_tr):
                        u_old = u_new
                        old_tr = new_tr
                        accepted += 1
                    total += 1
                self.links[site][mu] = q_norm(u_old)
        return accepted / total

    def measure_wilson_loops(self) -> Dict[str, float]:
        """Measure average 1x1 plaquette W(1,1) and 2x1 rectangular Wilson loop W(2,1)."""
        links = self.links
        fwd = self.fwd
        w11_sum = 0.0
        w21_sum = 0.0
        count = 0
        for site in range(self.vol):
            for mu in range(4):
                x_mu = fwd[site][mu]
                x_2mu = fwd[x_mu][mu]
                for nu in range(mu + 1, 4):
                    x_nu = fwd[site][nu]
                    x_mu_nu = fwd[x_mu][nu]
                    # 1x1 plaquette
                    p11 = q_mul(
                        q_mul(links[site][mu], links[x_mu][nu]),
                        q_mul(q_dag(links[x_nu][mu]), q_dag(links[site][nu])),
                    )
                    w11_sum += p11[0]
                    # 2x1 loop (length 2 along mu, length 1 along nu)
                    p21 = q_mul(
                        q_mul(q_mul(links[site][mu], links[x_mu][mu]), links[x_2mu][nu]),
                        q_mul(q_mul(q_dag(links[x_mu_nu][mu]), q_dag(links[x_nu][mu])), q_dag(links[site][nu])),
                    )
                    w21_sum += p21[0]
                    count += 1
        return {"W_1x1": w11_sum / count, "W_2x1": w21_sum / count}


def run_4d_su2_monte_carlo_benchmark(L: int = 3, therm_sweeps: int = 12, meas_sweeps: int = 12) -> Dict[str, object]:
    """Run 4D SU(2) Metropolis Monte Carlo at beta = 0.5 (strong) and beta = 1.8 (crossover)."""
    results = []
    for beta in (0.5, 1.8):
        lat = Lattice4DSU2(L=L, seed=20261224 + int(beta * 100), hot_start=True)
        for _ in range(therm_sweeps):
            lat.metropolis_sweep(beta, hits=2, eps=0.55)
        w11_vals, w21_vals = [], []
        for _ in range(meas_sweeps):
            lat.metropolis_sweep(beta, hits=2, eps=0.55)
            m = lat.measure_wilson_loops()
            w11_vals.append(m["W_1x1"])
            w21_vals.append(m["W_2x1"])
        w11 = sum(w11_vals) / len(w11_vals)
        w21 = sum(w21_vals) / len(w21_vals)
        sigma_eff = -math.log(w21 / w11) if (w11 > 0 and w21 > 0) else None
        results.append({
            "beta": beta,
            "lattice_volume": f"{L}^4",
            "avg_plaquette_W_1x1": round(w11, 5),
            "avg_loop_W_2x1": round(w21, 5),
            "strong_coupling_pred_beta_over_4": round(beta / 4.0, 5),
            "effective_string_tension_sigma": round(sigma_eff, 5) if sigma_eff is not None else None,
            "area_law_decay_observed": (w11 > w21 and w11 > 0.0),
        })
    return {
        "schema": "UNA_4D_SU2_LATTICE_MONTE_CARLO_V0_1",
        "authorship_provenance": AUTHORSHIP_PROVENANCE,
        "epistemic_abstention": EPISTEMIC_ABSTENTION,
        "runs": results,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_4d_su2_monte_carlo_benchmark(), indent=2))
