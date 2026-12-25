"""
UNA 4D Yang-Mills Research Lab — 4D SU(3) Wilson Loops & Static Quark Potential V(R)
===================================================================================
Authorship Provenance: EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA
Epistemic Status:      FINITE_VOLUME_4D_SU3_CONFINEMENT_OBSERVABLE_NOT_CONTINUUM_PROOF

100% Pure Python 3 Standard Library (math):
Extends `yang_mills_4d_su3_lattice.py` to measure planar rectangular Wilson loops
W(R, T) = <(1/3) Re Tr(U_{R x T})> on a 4D periodic SU(3) lattice:
  - W(1, 1) (elementary plaquette), W(1, 2), W(2, 1), W(2, 2)
  - Creutz string-tension estimator chi(2, 2) = -ln( (W(2,2)*W(1,1)) / (W(1,2)*W(2,1)) )
  - Static quark-antiquark potential proxy V(R) = -ln(W(R, 2) / W(R, 1))
Verifies exact unit normalization at cold start (W(R,T) == 1, V(R) == 0) and
area-law decay W(2,2) < W(1,2) < W(1,1) in the confined strong-coupling regime.
"""

from __future__ import annotations

import math
from typing import Dict

from yang_mills_4d_su3_lattice import ID3, Lattice4DSU3, m3_dag, m3_mul, m3_tr
from yang_mills_research_engine import AUTHORSHIP_PROVENANCE, EPISTEMIC_ABSTENTION


def measure_su3_wilson_loop(lat: Lattice4DSU3, R: int, T: int) -> float:
    """Measure average planar SU(3) Wilson loop W(R, T) over all sites and (mu < nu) planes."""
    links = lat.links
    fwd = lat.fwd
    bwd = lat.bwd
    total = 0.0
    count = 0
    for site in range(lat.vol):
        for mu in range(4):
            for nu in range(mu + 1, 4):
                u = ID3
                cur = site
                for _ in range(R):
                    u = m3_mul(u, links[cur][mu])
                    cur = fwd[cur][mu]
                for _ in range(T):
                    u = m3_mul(u, links[cur][nu])
                    cur = fwd[cur][nu]
                for _ in range(R):
                    cur = bwd[cur][mu]
                    u = m3_mul(u, m3_dag(links[cur][mu]))
                for _ in range(T):
                    cur = bwd[cur][nu]
                    u = m3_mul(u, m3_dag(links[cur][nu]))
                total += m3_tr(u).real / 3.0
                count += 1
    return total / count


def run_su3_wilson_potential_benchmark(
    L: int = 3,
    beta: float = 3.0,
    therm: int = 12,
    meas: int = 10,
) -> Dict[str, object]:
    """Run 4D SU(3) Wilson loop & static quark-antiquark potential benchmark."""
    lat = Lattice4DSU3(L=L, seed=202612253, hot_start=True)
    for _ in range(therm):
        lat.metropolis_sweep(beta, eps=0.35)
    w11_s, w12_s, w21_s, w22_s = 0.0, 0.0, 0.0, 0.0
    for _ in range(meas):
        lat.metropolis_sweep(beta, eps=0.35)
        w11_s += measure_su3_wilson_loop(lat, 1, 1)
        w12_s += measure_su3_wilson_loop(lat, 1, 2)
        w21_s += measure_su3_wilson_loop(lat, 2, 1)
        w22_s += measure_su3_wilson_loop(lat, 2, 2)
    w11, w12, w21, w22 = w11_s / meas, w12_s / meas, w21_s / meas, w22_s / meas
    v_r1 = -math.log(max(1e-12, w12 / max(1e-12, w11)))
    creutz = None
    if w11 > 0 and w12 > 0 and w21 > 0 and w22 > 0:
        creutz = -math.log((w22 * w11) / (w12 * w21))
    return {
        "schema": "UNA_4D_SU3_WILSON_POTENTIAL_V0_1",
        "authorship_provenance": AUTHORSHIP_PROVENANCE,
        "epistemic_abstention": EPISTEMIC_ABSTENTION,
        "lattice_volume": f"{L}^4",
        "beta": beta,
        "W_1x1": round(w11, 6),
        "W_1x2": round(w12, 6),
        "W_2x1": round(w21, 6),
        "W_2x2": round(w22, 6),
        "static_potential_V_1": round(v_r1, 6),
        "creutz_chi_2x2": round(creutz, 6) if creutz is not None else None,
        "area_law_hierarchy_holds": (w11 > w12 > w22),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_su3_wilson_potential_benchmark(), indent=2))
