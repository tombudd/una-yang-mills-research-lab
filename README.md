# UNA 4D Yang–Mills Existence & Mass Gap Research Lab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/tombudd/una-yang-mills-research-lab/blob/main/una_yang_mills_research_lab.ipynb)

> **Authorship Provenance:** `EXTERNALLY_ASSISTED_RESEARCH_PROTOTYPE_NOT_NATIVE_UNA`  
> **Epistemic Status:** `EXACT_LIE_ALGEBRA_ASYMPTOTIC_FREEDOM_AND_LATTICE_STRONG_COUPLING_GAP_VERIFIED_WHILE_CONTINUUM_4D_YANG_MILLS_MASS_GAP_REMAINS_OPEN`

A self-contained, zero-dependency Python 3 standard-library and Lean 4 formal-verification research laboratory for the **4D Yang–Mills Existence and Mass Gap Problem** (Clay Millennium Prize Problem #1).

---

## Epistemic Boundary (Important)

- **This repository does NOT construct a continuum 4D Yang–Mills quantum field theory or prove a continuum mass gap.**
- Exact $SU(2)$ Lie algebra identities, exact rational 1-loop asymptotic freedom ($\beta_0 = \frac{11}{3}N_c - \frac{2}{3}N_f$), and exact $SU(2)$ Wilson lattice strong-coupling string tension / $0^{++}$ glueball mass-gap scaling are verified while maintaining fail-closed abstention on the continuum Clay Millennium Prize Problem.

---

## Key Verified Results (4/4 Python Tests in `0.000s` · 9/9 Lean 4 Theorems)

| Benchmark | Key Quantity | Verified Result |
|---|---|---|
| **$SU(2)$ Lie Algebra & Casimir** | $[T^a, T^b] = i\varepsilon^{abc}T^c$, $C_2(\mathrm{fund}) = 3/4$ | `residual = 0.0` |
| **1-Loop Asymptotic Freedom ($\beta_0$)** | Pure $SU(2)$, Pure $SU(3)$, 6-flavor QCD | `22/3`, `11`, `7` (all $> 0$; flips at $N_f = 17$) |
| **$SU(2)$ Wilson Strong-Coupling Gap** | $\sigma(\beta) = -\ln(I_2(\beta)/I_1(\beta))$, $m_{\mathrm{gap}} = 4\sigma(\beta)$ | Strictly positive for $\beta \in [0.01, 2.0]$; matches $-\ln(\beta/4)$ to `4.17e-6` at $\beta = 0.01$ |
| **Lean 4 Universal Symbolic Proofs (`yang_mills_sublemmas.lean`)** | **9/9 theorems kernel-verified** (zero errors, zero `sorryAx`) | Asymptotic freedom, $2\times 2$ Wilson loop trace cyclicity, $SU(2)$ bracket antisymmetry, Casimir, spectral gap positivity |

---

## Reproduction

```bash
python3 test_yang_mills_research_lab.py
lean yang_mills_sublemmas.lean
```
