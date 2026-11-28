# AXONPHYX Public Benchmark Verification & Parity Audit

> **Scope:** Automated numerical verification against CalculiX 2.21 and closed-form analytical solutions. This is a numerical verification study only — **no experimental validation** is claimed, and these reports are **not** formal ASME V&V 40 certifications.

All volumetric `C3D10` meshes, field arrays, weak PDE residuals (R<sub>PDE</sub> = ||r<sub>weak</sub>||<sub>2</sub> / ||f<sub>ext</sub>||<sub>2</sub>), and CalculiX 2.21 cross-checks recorded below originate from live execution on an air-gapped workstation equipped with an 8 GB NVIDIA Quadro M4000 GPU.

## 1. Apple-to-Apple Parity Against CalculiX 2.21 (`scripts/crosscheck_ccx.py`)

Both exported decks run directly in `/usr/bin/ccx 2.21` (`EXIT = 0`, `0` errors, `0` warnings) using identical boundary conditions, loads, mesh ordering, and material properties:

| Metric | Benchmark 01 — Hip Stem (`Ti-6Al-4V`) | Benchmark 02 — Cooling Manifold (`316L`) |
| :--- | :---: | :---: |
| Element type / mesh size | `C3D10` (`12,304` nodes / `7,073` elems) | `C3D10` (`14,945` nodes / `7,903` elems) |
| Target mesh size h<sub>max</sub> | 1.0 mm | 1.2 mm (0.4 mm ports) |
| Minimum Jacobian det(J) | 5.405 × 10<sup>−5</sup> > 0 | 4.511 × 10<sup>−2</sup> > 0 |
| Weak PDE residual R<sub>PDE,max</sub> (`||r_weak||₂ / ||f_ext||₂`) | `0.0149` (screening limit ≤ 0.05) | `0.000497` (10× tighter than 0.005) |
| Displacement \|u\|<sub>max</sub> (AXONPHYX vs. `ccx`) | `0.87950 mm` vs. `0.87949 mm` | `0.05169 mm` vs. `0.05089 mm` |
| **Relative `L2` error on `u` (all nodes)** | **`0.011%`** (corr `1.000000`) | **`1.690%`** (corr `0.999972`) |
| Interior σ<sub>vm</sub> p99 (excl. clamped BCs) | `122.08 MPa` vs. `122.08 MPa` | `95.55 MPa` vs. `95.52 MPa` |
| **Relative `L2` error on interior `σ_vm`** | **`0.038%`** (corr `1.000000`) | **`0.669%`** (corr `0.999905`) |
| Peak temperature T<sub>max</sub> at t = 4.0 s (AXONPHYX vs. `ccx`) | — (isothermal mechanical) | `353.189 K` vs. `354.410 K` (−1.221 K) |
| **Relative `L2` error on `T − T₀` (all nodes)** | — | **`0.570%`** (corr `0.999979`) |
| Execution time (AXONPHYX warm GPU vs. `ccx OMP=4`) | `20.12 s` *(3-step AMG)* vs. `14.08 s` | **`6.85 s`** vs. `63.83 s` (**9.3× faster**) |
| OOD verdict & Conformal UQ status | `VERIFICATION_REQUIRED` (`INVALIDATED_OOD`) | `VERIFICATION_REQUIRED` (`INVALIDATED_OOD`) |

### Isolated Ablation on Manifold Robin Quadrature (`T3` vs. `T6` on `C3D10`)

To verify that thermal discrepancies were resolved at the root cause rather than masked, we isolated surface selection and boundary element order on the `14,945`-node `C3D10` manifold against CalculiX 2.21 (`t = 4.0 s`, 5 implicit steps, `h = 6,500 W/m²·K`, `T_fluid = 355 K`, `T_0 = 293 K`):

| Configuration | `ccx` T<sub>max</sub> | AXONPHYX T<sub>max</sub> | `L2` Error on `T − T₀` | Nodal Corr. |
| :--- | :---: | :---: | :---: | :---: |
| 1 surface (`ROBIN_WALL`), old corner-only `T3` Robin | `335.867 K` | `347.816 K` (+11.95 K) | `23.865%` | `0.972643` |
| 1 surface (`ROBIN_WALL`), exact 6-pt Dunavant **`T6`** Robin | `335.867 K` | `335.676 K` (−0.19 K) | **`0.191%`** | `0.999998` |
| 2 surfaces (`ROBIN_WALL + COOLING_SLEEVE`), old `T3` Robin | `354.407 K` | `355.062 K` (+0.66 K) | `26.861%` | `0.972887` |
| 2 surfaces (`ROBIN_WALL + COOLING_SLEEVE`), exact **`T6`** Robin | `354.407 K` | `353.189 K` (−1.22 K) | **`0.570%`** | `0.999978` |

## 2. Closed-Form Analytical Verification (`scripts/verify_analytical_benchmarks.py`)

| Analytical Benchmark | Reference Solution | CalculiX 2.21 Verification | Status |
| :--- | :--- | :---: | :---: |
| **Thick-walled Lamé cylinder** (`C3D8`, R<sub>i</sub> = 20 mm, R<sub>o</sub> = 40 mm, p<sub>i</sub> = 100 MPa) | Exact plane-strain radial u<sub>r</sub>(r) | `rel_L2(u_r) = 0.168%` | **PASS** |
| **1D semi-infinite Robin conduction** (`316L`, h = 6,500 W/m²·K, t = 4.0 s) | Carslaw & Jaeger exact `erfc` (T<sub>surf</sub> = `336.94 K`) | T<sub>surf</sub> = `336.86 K`, `rel_L2(T − T₀) = 0.430%` | **PASS** |
| **3D cantilever beam in bending** (`C3D8I`, L = 100 mm, 10×10 mm, F = 1 kN) | Timoshenko tip deflection `3.5432 mm` | `3.4808 mm`, `rel_err = 1.762%` | **PASS** |

## 3. Out-of-Domain Discipline & Modeling Scope

- **No conformal guarantee on OOD cases:** Both CAD assemblies sit far outside the cylindrical calibration envelope (`d_spec = 165–177 > 3.0`). Exchangeability is violated and the direct 3D AMG solver path is executed rather than a neural surrogate pass. Consequently, all 95% conformal intervals and sealing confidence claims are explicitly **invalidated** (`INVALIDATED_OOD_NO_GUARANTEE`, `conformal_guarantee_valid = False`).
- **Monolithic meshes vs. contact:** Both public STEP files are single-body monolithic meshes. Therefore, the CalculiX `.inp` cross-checks validate the 3D volumetric mechanical and transient thermal fields (with `*PLASTIC` Voce on Benchmark 01). Contact pressures (`187.3 MPa` hip, `55.6 MPa` manifold) are **analytical interference-fit estimates**, not nonlinear 2-body contact solves.
- **Closed-loop active learning:** Out-of-domain cases can dispatch an independent CalculiX / `code_aster` solve followed by continuous low-rank (LoRA) adapter fine-tuning; samples used for LoRA adaptation are strictly excluded from the held-out conformal calibration split (`n = 50`).

## 4. Workstation Hardware Footprint

- **GPU:** NVIDIA Quadro M4000 (8,192 MiB VRAM)
- **Peak cumulative VRAM during live C3D10 solves:** `1.90 GiB` (well below 2.5 GiB guard; automatic thermal pause at ≥ 78 °C until ≤ 70 °C)
- **WebGL1 3D viewport footprint:** `12.5–12.8 MiB` VRAM with automatic `WEBGL_lose_context` release during GPU compute
- **Browser audit (`1920×1080` Chromium):** `0` uncaught page errors, strict CSP (`style-src 'self'`, `script-src 'self'`, `img-src 'self' data:`)
