# AXONPHYX Public Benchmark Verification & Parity Audit (`v0.3.0`)

> **Scope:** Automated numerical verification against CalculiX 2.21 and closed-form analytical solutions. This is a numerical verification study only — **no experimental validation** is claimed, and these reports are **not** formal ASME V&V 40 certifications.

All volumetric meshes, field arrays, weak PDE residuals (`R_PDE = ||r_weak||_2 / ||f_ext||_2`), and CalculiX 2.21 cross-checks recorded below originate from live execution on an air-gapped workstation equipped with an 8 GB NVIDIA Quadro M4000 GPU.

---

## 1. Live AXONPHYX 5-Case Verification Suite (`scripts/verify_analytical_benchmarks.py`)

Each case in [03_verification_suite/](03_verification_suite/) publishes both the CalculiX `.inp` deck and live AXONPHYX solver output arrays (`*_axonphyx.json`) computed on the identical mesh:

| # | Benchmark | AXONPHYX Solver Executed | AXONPHYX vs. Exact Theory | AXONPHYX vs. CalculiX 2.21 | Status |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **01** | **Thick-Walled Lamé Elastic Cylinder** (`C3D8`, `316L`, R<sub>i</sub> = 20, R<sub>o</sub> = 40, p<sub>i</sub> = 100 MPa) | Direct 3-level AMG PCG (`R_PDE = 6.81 × 10⁻⁶`) | `rel_L2(u_r)` = **`0.168%`** | `rel_L2(u)` = **`0.000%`** | **PASS** |
| **02** | **1D Semi-Infinite Robin Conduction** (`C3D8`, `316L`, h = 6,500 W/m²·K, t = 4.0 s) | Direct Scalar AMG Euler (`R_PDE = 1.54 × 10⁻¹⁰`) | `rel_L2(T − T₀)` = **`0.430%`** (`336.86` vs. `336.94 K`) | `rel_L2(T − T₀)` = **`0.000%`** | **PASS** |
| **03** | **3D Cantilever Beam** (`C3D10`, `825` nodes, `Ti-6Al-4V`, L = 100 mm, F = 1 kN) | Direct 3-level AMG `C3D10` (`R_PDE = 8.58 × 10⁻⁵`) | Tip u<sub>z</sub> = **`1.688%`** (`3.4834` vs. `3.5432 mm`) | `rel_L2(u)` = **`0.000%`** | **PASS** |
| **04** | **2-Body Non-Conforming Frictional Contact** (`C3D8`, liner `5×16×5` vs. jacket `6×21×7`, δ<sub>fit</sub> = 0.04 mm, μ = 0.15, p<sub>in</sub> = 100 MPa) | **3D Dual-Mortar Augmented Lagrangian** (`R_PDE = 4.04 × 10⁻³`, max normal gap `< 10⁻³ mm`) | p<sub>c</sub> = **`1.13%`** (`82.70` vs. `83.64 MPa`), radial σ<sub>rr</sub> **`0.47%`**, hoop σ<sub>θθ</sub> **`2.82%`** | **`0.29%`** on p<sub>c</sub> (`82.70` vs. `82.46 MPa`), σ<sub>rr</sub> **`1.88%`**, σ<sub>θθ</sub> **`4.74%`**, `L2(u)` **`3.42%`** | **PASS** |
| **05** | **Elastoplastic Thick-Walled Cylinder** (`C3D8`, `316L` `*PLASTIC` Voce, σ<sub>y0</sub> = 290 MPa, Q = 480 MPa, b = 5.2, p<sub>i</sub> = 240 MPa) | **3D J2 Voce Newton-AMG** (`R_PDE = 3.89 × 10⁻⁴`, `192/192` elements yielded) | *(Isotropic Voce)* | `L2(u)` = **`0.335%`** (`0.16840` vs. `0.16760 mm`), `L2(σ_vm)` = **`0.047%`** (`308.77` vs. `308.58 MPa`), **`L2(PEEQ)` = `0.354%`** (`0.00773` vs. `0.00770`) | **PASS** |

---

## 2. Industrial `C3D10` CAD Parity Against CalculiX 2.21 (`scripts/crosscheck_ccx.py`)

Both exported industrial decks run directly in `/usr/bin/ccx 2.21` (`EXIT = 0`, `0` errors, `0` warnings) using identical boundary conditions, loads, mesh ordering, and material properties. Because both assemblies are flagged out-of-domain (`d_spec = 165–177 > 3.0`), AXONPHYX executes its **direct GPU matrix-free AMG physical solver** (not a neural surrogate pass):

| Metric | Benchmark 01 — Hip Stem (`Ti-6Al-4V`, Elastic Regime) | Benchmark 02 — Cooling Manifold (`316L`, Coupled 5-Step) |
| :--- | :---: | :---: |
| Element type / mesh size | `C3D10` (`12,304` nodes / `7,073` elems) | `C3D10` (`14,945` nodes / `7,903` elems) |
| Target mesh size h<sub>max</sub> | 1.0 mm | 1.2 mm (0.4 mm ports) |
| Minimum Jacobian det(J) | 5.405 × 10<sup>−5</sup> > 0 | 4.511 × 10<sup>−2</sup> > 0 |
| Displacement \|u\|<sub>max</sub> (AXONPHYX vs. `ccx`) | `0.87950 mm` vs. `0.87949 mm` | `0.05169 mm` vs. `0.05089 mm` |
| **Relative `L2` error on `u` (all nodes)** | **`0.018%`** (corr `1.000000`) | **`1.690%`** (corr `0.999972`) |
| Interior σ<sub>vm</sub> p99 (excl. clamped BCs) | `122.08 MPa` vs. `122.08 MPa` | `95.55 MPa` vs. `95.52 MPa` |
| **Relative `L2` error on interior `σ_vm`** | **`0.077%`** (corr `1.000000`) | **`0.669%`** (corr `0.999905`) |
| Peak temperature T<sub>max</sub> at t = 4.0 s | — (isothermal mechanical) | `353.189 K` vs. `354.410 K` (−1.221 K) |
| **Relative `L2` error on `T − T₀` (all nodes)** | — | **`0.570%`** (corr `0.999979`) |
| Internal weak PDE residual R<sub>PDE,max</sub> | `0.0165` *(screening limit ≤ 0.05; ref. L2 = `0.018%`)* | `0.000497` *(10× tighter than 0.005)* |
| Mode-I NASGRO driving stress (`σ_1` neck `x ≥ −70 mm`) | `111.74 MPa` (`FE_NECK_MAX_PRINCIPAL_S1`; `ccx` surface extrap. `132.44 MPa`) | — |
| OOD verdict & Conformal UQ status | `VERIFICATION_REQUIRED` (`INVALIDATED_OOD`) | `VERIFICATION_REQUIRED` (`INVALIDATED_OOD`) |

### CalculiX 2.21 Linear Solver Timing Comparison (Same Workstation)

Ubuntu's `/usr/bin/ccx 2.21` binary links **SPOOLES** and built-in PCG iterative solvers only; **PaStiX and PARDISO are not linked** (`*ERROR: PASTIX/PARDISO library is not linked`). No unqualified speedup claim against PaStiX/PARDISO is made:

| Benchmark | AXONPHYX Direct GPU AMG (Warm, Quadro M4000) | `ccx` `SPOOLES` (`OMP=1`) | `ccx` `SPOOLES` (`OMP=4`) | `ccx` `ITERATIVE SCALING` (`OMP=4`) | `ccx` `ITERATIVE CHOLESKY` (`OMP=4`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **01 — Hip Stem** (`12,304` nodes) | `20.1–33.7 s` *(3 load steps)* | `23.08 s` | **`13.97 s`** | `41.36 s` | `45.60 s` |
| **02 — Cooling Manifold** (`14,945` nodes) | **`6.85 s`** *(5 coupled steps)* | `105.92 s` | `63.97 s` | *Failed to converge* | *Failed to converge* |

### Isolated Ablation on Manifold Robin Quadrature (`T3` vs. `T6` on `C3D10`)

To verify that thermal discrepancies were resolved at the root cause rather than masked, we isolated surface selection and boundary element order on the `14,945`-node `C3D10` manifold against CalculiX 2.21 (`t = 4.0 s`, 5 implicit steps, `h = 6,500 W/m²·K`, `T_fluid = 355 K`, `T_0 = 293 K`):

| Configuration | `ccx` T<sub>max</sub> | AXONPHYX T<sub>max</sub> | `L2` Error on `T − T₀` | Nodal Corr. |
| :--- | :---: | :---: | :---: | :---: |
| 1 surface (`ROBIN_WALL`), old corner-only `T3` Robin | `335.867 K` | `347.816 K` (+11.95 K) | `23.865%` | `0.972643` |
| 1 surface (`ROBIN_WALL`), exact 6-pt Dunavant **`T6`** Robin | `335.867 K` | `335.676 K` (−0.19 K) | **`0.191%`** | `0.999998` |
| 2 surfaces (`ROBIN_WALL + COOLING_SLEEVE`), old `T3` Robin | `354.407 K` | `355.062 K` (+0.66 K) | `26.861%` | `0.972887` |
| 2 surfaces (`ROBIN_WALL + COOLING_SLEEVE`), exact **`T6`** Robin | `354.407 K` | `353.189 K` (−1.22 K) | **`0.570%`** | `0.999978` |

---

## 3. Out-of-Domain Discipline, Analytical Contact Delta, and Modeling Boundaries

- **No conformal guarantee on OOD cases:** Both CAD assemblies sit far outside the cylindrical calibration envelope (`d_spec = 165–177 > 3.0`). Exchangeability is violated and the direct 3D AMG solver path is executed rather than a neural surrogate pass. Consequently, all 95% conformal intervals and sealing confidence claims are explicitly **invalidated** (`INVALIDATED_OOD_NO_GUARANTEE`, `conformal_guarantee_valid = False`).
- **Manifold Analytical Shrink-Fit Formula & `40.1 → 55.6 MPa` Delta:** Because the manifold STEP file is a single-body monolithic mesh, `SHRINK_CONTACT` pressure is post-processed with the analytical sleeve stiffness equation `p_c = max(0, k_n · (δ_fit + u_r))`, where `k_n = E · (r_o² − r_c²) / [r_c · ((1 + ν) r_o² + (1 − ν) r_c²)] = 1,442.54 MPa/mm` (`E = 193 GPa`, `ν = 0.30`, `r_c = 32.5 mm`, `r_o = 42.5 mm`). At `δ_fit = 0.030 mm` cold (`u_r = 0`), `p_c,cold = 43.28 MPa`. In `v0.1.0` (before coupled `*EXPANSION` `α = 1.6 × 10⁻⁵ /K` was enabled on the corrected 2-surface `T6` thermal field), mean radial displacement on `SHRINK_CONTACT` was `−0.00220 mm`, giving `40.1 MPa`. From `v0.2.0` onward, coupled radial thermal expansion raised mean `u_r` to `+0.00854 mm`, yielding `55.6 MPa`. True 2-body nonlinear frictional contact is validated independently in Verification Suite Case 04 (`0.29%` vs. `ccx *CONTACT PAIR`).
- **Plasticity vs. Ductile Softening:** Benchmark 01 remains elastic (`198.8 MPa ≪ 880 MPa`), so active J2 isotropic Voce elastoplasticity (`PEEQ_max = 0.77%`, `192/192` yielded elements) is verified against CalculiX `*PLASTIC` in Verification Suite Case 05 (`0.354%` L2 error on `PEEQ`). Ductile softening (`D > 0`) is not natively supported by CalculiX 2.21 without a custom UMAT and is verified by internal energy-release gates rather than `ccx`.

---

## 4. Workstation Hardware Footprint

- **GPU:** NVIDIA Quadro M4000 (8,192 MiB VRAM)
- **Peak cumulative VRAM during live C3D10 solves:** `1.99 GiB` (well below 2.5 GiB guard; automatic thermal pause at ≥ 78 °C until ≤ 70 °C)
- **WebGL1 3D viewport footprint:** `12.5–12.8 MiB` VRAM with automatic `WEBGL_lose_context` release during GPU compute
- **Browser audit (`1920×1080` Chromium):** `0` uncaught page errors, strict CSP (`style-src 'self'`, `script-src 'self'`, `img-src 'self' data:`)
