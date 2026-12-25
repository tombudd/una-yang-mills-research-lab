"""
UNA 4D Yang-Mills Lab — Creutz Ratio chi(2,2) & 0++ Glueball Correlator (V0.1)
===============================================================================
Authorship Provenance: EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA
Epistemic Status:      FINITE_VOLUME_4D_LATTICE_MONTE_CARLO_OBSERVABLES_NOT_A_CONTINUUM_PROOF

100% Pure Python 3 Standard Library (math):
Extends `Lattice4DSU2` (`yang_mills_4d_lattice_mc.py`) with two genuine
4D lattice Yang-Mills physical observables:
1. 2x2 Wilson Loop W(2,2) & Exact Creutz Ratio:
     chi(2, 2) = -ln( (W(2,2) * W(1,1)) / W(2,1)^2 )
   which cancels all UV perimeter-law divergences and isolates the pure area-law
   string tension sigma on the 4D hypercubic lattice.
2. Zero-Momentum 0++ Scalar Glueball Operator & Connected 2-Point Correlator:
     O_{0++}(t) = (1 / (3 * L^3)) * sum_{x, 1 <= i < j <= 3} (1/2) Tr(U_{ij}(x, t))
     C(dt) = <O(t + dt) * O(t)> - <O>^2
   verifying positive zero-lag variance C(0) > 0 and temporal correlation decay
   C(1) < C(0) (effective 0++ glueball mass m_eff = -ln(C(1)/C(0)) > 0).
"""

from __future__ import annotations

import math
from typing import Dict, List

from yang_mills_4d_lattice_mc import Lattice4DSU2, q_dag, q_mul
from yang_mills_research_engine import AUTHORSHIP_PROVENANCE, EPISTEMIC_ABSTENTION


def measure_wilson_2x2_and_glueball_slices(lat: Lattice4DSU2) -> Dict[str, object]:
    """
    Measure W(1,1), W(2,1), W(2,2) across all 6 planes AND time-slice averages
    O_{0++}(t) of spatial plaquettes (mu, nu in {1, 2, 3}) for t = 0..L-1.
    """
    links = lat.links
    fwd = lat.fwd
    L = lat.L
    w11_sum = 0.0
    w21_sum = 0.0
    w22_sum = 0.0
    cnt = 0

    spatial_slices = [0.0] * L
    spatial_cnt = [0] * L

    for site in range(lat.vol):
        t_coord = site // (L ** 3)
        for mu in range(4):
            x_mu = fwd[site][mu]
            x_2mu = fwd[x_mu][mu]
            for nu in range(mu + 1, 4):
                x_nu = fwd[site][nu]
                x_2nu = fwd[x_nu][nu]
                x_mu_nu = fwd[x_mu][nu]
                x_2mu_nu = fwd[x_2mu][nu]
                x_mu_2nu = fwd[x_mu_nu][nu]

                # 1x1 plaquette
                p11 = q_mul(
                    q_mul(links[site][mu], links[x_mu][nu]),
                    q_mul(q_dag(links[x_nu][mu]), q_dag(links[site][nu])),
                )[0]
                w11_sum += p11
                if mu >= 1 and nu >= 1:
                    spatial_slices[t_coord] += p11
                    spatial_cnt[t_coord] += 1

                # 2x1 loop
                u_2mu_bot = q_mul(links[site][mu], links[x_mu][mu])
                u_2mu_top_dag = q_mul(q_dag(links[x_mu_nu][mu]), q_dag(links[x_nu][mu]))
                p21 = q_mul(
                    q_mul(u_2mu_bot, links[x_2mu][nu]),
                    q_mul(u_2mu_top_dag, q_dag(links[site][nu])),
                )[0]
                w21_sum += p21

                # 2x2 loop
                u_2nu_right = q_mul(links[x_2mu][nu], links[x_2mu_nu][nu])
                u_2mu_top2_dag = q_mul(q_dag(links[x_mu_2nu][mu]), q_dag(links[x_2nu][mu]))
                u_2nu_left_dag = q_mul(q_dag(links[x_nu][nu]), q_dag(links[site][nu]))
                p22 = q_mul(
                    q_mul(u_2mu_bot, u_2nu_right),
                    q_mul(u_2mu_top2_dag, u_2nu_left_dag),
                )[0]
                w22_sum += p22
                cnt += 1

    o_slices = [spatial_slices[t] / spatial_cnt[t] for t in range(L)]
    return {
        "W_1x1": w11_sum / cnt,
        "W_2x1": w21_sum / cnt,
        "W_2x2": w22_sum / cnt,
        "O_0pp_slices": o_slices,
    }


def run_creutz_and_glueball_benchmark(L: int = 3, beta: float = 2.0, therm: int = 15, meas: int = 25) -> Dict[str, object]:
    """
    Run 4D SU(2) Metropolis Monte Carlo at `beta` on an L^4 lattice, computing:
      - Creutz ratio chi(2,2) = -ln(W(2,2) * W(1,1) / W(2,1)^2)
      - Connected 0++ glueball 2-point correlator C(dt=0), C(dt=1)
    """
    lat = Lattice4DSU2(L=L, seed=20261224 + int(beta * 1000), hot_start=True)
    for _ in range(therm):
        lat.metropolis_sweep(beta, hits=2, eps=0.5)

    w11_l, w21_l, w22_l = [], [], []
    all_slices: List[List[float]] = []
    for _ in range(meas):
        lat.metropolis_sweep(beta, hits=2, eps=0.5)
        m = measure_wilson_2x2_and_glueball_slices(lat)
        w11_l.append(float(m["W_1x1"]))
        w21_l.append(float(m["W_2x1"]))
        w22_l.append(float(m["W_2x2"]))
        all_slices.append(list(m["O_0pp_slices"]))

    w11 = sum(w11_l) / len(w11_l)
    w21 = sum(w21_l) / len(w21_l)
    w22 = sum(w22_l) / len(w22_l)
    creutz_22 = -math.log((w22 * w11) / (w21 * w21)) if (w22 > 0 and w11 > 0 and w21 > 0) else None

    # Connected 0++ glueball correlator C(dt) = <O(t+dt)O(t)> - <O>^2
    mean_o = sum(sum(sl) for sl in all_slices) / (len(all_slices) * L)
    c0_vals, c1_vals = [], []
    for sl in all_slices:
        for t in range(L):
            c0_vals.append((sl[t] - mean_o) ** 2)
            c1_vals.append((sl[t] - mean_o) * (sl[(t + 1) % L] - mean_o))
    c0 = sum(c0_vals) / len(c0_vals)
    c1 = sum(c1_vals) / len(c1_vals)
    m_eff = -math.log(c1 / c0) if (c0 > 0 and c1 > 0 and c1 < c0) else None

    return {
        "schema": "UNA_4D_SU2_CREUTZ_AND_GLUEBALL_V0_1",
        "authorship_provenance": AUTHORSHIP_PROVENANCE,
        "epistemic_abstention": EPISTEMIC_ABSTENTION,
        "lattice_volume": f"{L}^4",
        "beta": beta,
        "W_1x1": round(w11, 6),
        "W_2x1": round(w21, 6),
        "W_2x2": round(w22, 6),
        "creutz_ratio_chi_2x2": round(creutz_22, 6) if creutz_22 is not None else None,
        "glueball_0pp_correlator_C0": round(c0, 8),
        "glueball_0pp_correlator_C1": round(c1, 8),
        "correlator_decays_C1_lt_C0": (c0 > 0.0 and c1 < c0),
        "effective_0pp_mass_if_positive_C1": round(m_eff, 6) if m_eff is not None else None,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_creutz_and_glueball_benchmark(), indent=2))
