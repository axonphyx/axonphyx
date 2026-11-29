![AXONPHYX Banner](assets/axonphyx-banner.png)

# AXONPHYX

**Air-gapped 3D hybrid thermomechanical solver: `2.33 ms` conformal-calibrated screening in-domain, `AUROC 1.0000` OOD guardrail, `< 1.7%` L2 direct GPU FEA parity vs. CalculiX 2.21, and `K = 16` Few-Shot LoRA (`N* = 16.5` break-even).**

`282/282 CalculiX 2.21 PASS (0 Errors)` · `In-Domain: 2.33 ms + 95% Split-Conformal UQ` · `OOD Guard: AUROC 1.0000` · `Few-Shot LoRA: ~32 KB · 0.000% Forgetting` · `Air-Gapped < 2.0 GiB VRAM`

This repository publishes the verifiable numerical evidence behind AXONPHYX: sealed outputs from a **282-run blind verification campaign** against `/usr/bin/ccx 2.21`, **two real industrial 3D `C3D10` CAD benchmarks**, a **5-case analytical & nonlinear suite** (2-body Dual-Mortar contact & J2 Voce elastoplasticity), SHA-256 verified `.inp` / `.k` decks, and standalone Python 3 verification scripts.

---

## 1. Three Operating Regimes at a Glance (`282` Verified CalculiX 2.21 Runs)

AXONPHYX eliminates the trade-off between neural speed and finite-element trustworthiness by strictly separating **in-domain screening**, **out-of-domain direct physics fallback**, and **isolated few-shot adaptation**:

| Operating Regime | Verified Performance vs. CalculiX 2.21 | Uncertainty & Safety Guarantee | Measured Footprint |
| :--- | :--- | :--- | :--- |
| **1. In-Domain Screening**<br>(`in_domain = True`, blind `N_test = 60`, `316L`) | Pure neural inference: **`2.33 ms`** (`L2(u) = 1.30%`, `L2(ΔT) = 1.35%`, **worst node `0.47 K`**, `L2(σ_vm) = 3.25%`). Optional Hybrid AMG polish: worst case **`≤ 0.58%`**, `R_PDE ≤ 9.97 × 10⁻⁴`. | **95% Split-Conformal UQ** (`n_cal = 55` disjoint): **`96.7%` / `98.3%` / `100.0%`** empirical coverage, **`0` exclusions**, **`0.00%` false OOD alarms**. | `< 1.85 GiB` VRAM<br>(Quadro M4000 8 GB) |
| **2. Out-of-Domain Fallback**<br>(`VERIFICATION_REQUIRED`, `60` ID vs. `30` OOD) | Surrogate **bypassed** → Direct GPU matrix-free AMG solver: **`< 1.7%` L2** on 2 industrial `C3D10` CADs (`0.018%–1.690%`) & **`< 3.5%`** across 6 multiphysics regimes (plasticity `PEEQ`, 2-body Dual-Mortar contact, extreme `CuCrZr`). | **`AUROC = 1.0000`**, **`0.00%` FNR (`0/30`)**, **`0.00%` FPR (`0/60`)**, `4.8×` margin. **100% conformal invalidation (`30/30` `INVALIDATED_OOD`)** — zero silent extrapolation. | `6.85 s` (15k manifold)<br>`1.90 GiB` peak VRAM |
| **3. Few-Shot Adaptation**<br>(`OOD → FEA → LoRA`, unseen `CuCrZr`, 3 seeds) | **`K = 16` FEA runs + `6.64 s` GPU** drops blind error from `27.6% u / 55.0% ΔT` to **`2.14% u / 1.88% ΔT`** (`AL K₀=2`) or **`2.91% / 1.37%`** (`Cold-Start K₀=0`). | Stratum-isolated **`~32 KB` LoRA adapter**: **`0.000%` catastrophic forgetting** on ID `316L` (vs. `25.35% / 32.99%` without isolation). Post-adapt UQ: `96.7%–100.0%`. | Break-even **`N* = 16.1`** (`SPOOLES 4T`) / **`N* = 16.5`** (`5×` fast `PaStiX/MUMPS`) |

---

## 2. Don't Trust Slides — Verify Locally in 60 Seconds

Every checksum, exported `.inp` / `.k` mesh, analytical/nonlinear benchmark, and industrial `C3D10` cross-check can be audited locally using Python 3 stdlib + `/usr/bin/ccx`:

```bash
# 1. Verify all 22 SHA-256 checksums and inspect every exported .inp / .k deck (no solver needed)
python3 scripts/verify_benchmarks.py

# 2. Run CalculiX 2.21 live on all 5 verification cases (exact theory + 2-body contact + PEEQ plasticity)
python3 scripts/verify_analytical_benchmarks.py

# 3. Reproduce the live CalculiX 2.21 apple-to-apple cross-check on both industrial C3D10 CADs (< 5% L2 gate)
python3 scripts/crosscheck_ccx.py
```

---

## 3. Blind Verification Campaign (`282` Runs — Sealed Proofs & Figures)

All four 300-DPI figures below are generated directly from the SHA-256 sealed JSON datasets published in [demos/04_blind_validation/](demos/04_blind_validation/) (strict geometry-disjoint splits sealed prior to solver execution, zero data leakage).

### A. Amortized Wall-Clock ROI & Break-Even `N*` (`14,945`-Node `C3D10` Manifold)

Counting the full upfront cost of **`K = 16` reference FEA solves + `6.64 s` LoRA GPU adaptation + `2.07 ms` inference**, AXONPHYX breaks even at **`N* = 16.1` evaluations** vs. `CalculiX SPOOLES 4T` (`63.97 s/eval`) and **`N* = 16.5` evaluations** even against a **`5×` faster industrial direct solver** (`PaStiX/MUMPS`, `12.80 s/eval`) — delivering **`> 12×` cumulative speedup** across a 200-design sweep. *(On the lightweight `220`-node conduit at `0.789 s/eval`, break-even is `N* = 24.5`.)*

![Amortized Wall-Clock Compute & Break-Even N*](assets/validation/fig4_pareto_amortized_compute_time_en.png)

### B. In-Distribution Parity & 95% Split-Conformal Coverage (`N_test = 60` Blind, `316L`)

At **`2.33 ms`** pure neural inference, blind field errors sit at `1.30%` median `L2(u)`, `1.35%` median `L2(ΔT)` (worst-node error across all 60 cases = **`0.472 K`**, median `0.071 K`), and `3.25%` median `L2(σ_vm)`. Disjoint Split-Conformal 95% intervals (`n_cal = 55`) achieve **`96.7%` (`u_max`), `98.3%` (`ΔT_max`), and `100.0%` (`σ_vm,max`)** with `0` exclusions. *(Note: the raw neural residual is `R_PDE ≈ 0.30`; enabling Hybrid AMG polish immediately restores `R_PDE ≤ 9.97 × 10⁻⁴` and `< 0.58%` worst-case field error.)*

![In-Distribution Calibration & Blind Field Parity](assets/validation/fig1_id_calibration_and_parity_en.png)

### C. Out-of-Domain Separation (`AUROC = 1.0000`) & 6-Regime Multiphysics Fallback Parity

Across `60` ID vs. `30` OOD cases spanning **Medical Implants (`Ti-6Al-4V`)** and **Data Center Liquid Cooling (`316L` / `CuCrZr`)**, the composite spectral + physical OOD detector achieves **`AUROC = 1.0000`** (`0/30` FNR, `0/60` FPR, `4.8×` separation margin) and invalidates **`30/30`** conformal bounds. Direct GPU physics fallback matches `CalculiX 2.21` within **`< 3.5%`** across all 6 nonlinear regimes (including `Ti-6Al-4V` J2 Voce plasticity `L2(PEEQ) = 0.601%`, 2-body Morse-taper contact `0.10%` vs. Lamé / `3.43%` vs. `ccx`, extreme `CuCrZr` thermal shock `-0.02 K`, and 2-body `316L` sealing contact `0.77%` vs. Lamé / `2.53%` vs. `ccx`).

![OOD Detector Separation & Direct Fallback Multiphysics Parity](assets/validation/fig2_ood_detection_and_multiphysics_parity_en.png)

### D. Few-Shot LoRA Adaptation (`K = 0..32`, 3 Seeds) & Zero Catastrophic Forgetting

On an unseen high-conductivity **`CuCrZr`** alloy (`k = 320 W/m·K`, `h = 15,000 W/m²·K`, `N_test = 30` blind, 3 independent seeds, no manual boundary cherry-picking), **`K = 16` FEA solves (`6.64 s` GPU)** reduce blind error from `27.61% u / 55.03% ΔT` down to **`2.14% u / 1.88% ΔT`** (`AL K₀=2`) and **`2.91% u / 1.37% ΔT`** (`Cold-Start K₀=0`). Stratum-isolated **`~32 KB`** LoRA adapters guarantee **`0.000%` catastrophic forgetting** on the original `316L` family (vs. `25.35% u / 32.99% ΔT` degradation without isolation).

![Few-Shot LoRA Adaptation Curves & Zero Forgetting](assets/validation/fig3_fewshot_lora_adaptation_curves_en.png)

---

## 4. Live 5-Case Verification Suite (`scripts/verify_analytical_benchmarks.py`)

All 5 benchmarks in [demos/03_verification_suite/](demos/03_verification_suite/) publish **both** the exact `.inp` deck and live AXONPHYX output arrays (`*_axonphyx.json`), executed live against `/usr/bin/ccx 2.21`:

| Case | Verification Benchmark | AXONPHYX Solver Executed | AXONPHYX vs. Exact Theory | AXONPHYX vs. CalculiX 2.21 | Status |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **01** | **Thick-Walled Lamé Cylinder** (`C3D8`, `316L`, p<sub>i</sub> = 100 MPa) | Direct 3-level AMG PCG | `rel_L2(u_r)` = **`0.168%`** | `rel_L2(u)` = **`0.000%`** | **PASS** |
| **02** | **1D Semi-Infinite Robin `erfc`** (`C3D8`, `316L`, t = 4.0 s) | Direct Scalar AMG Euler | `rel_L2(T − T₀)` = **`0.430%`** | `rel_L2(T − T₀)` = **`0.000%`** | **PASS** |
| **03** | **3D Cantilever Beam** (`C3D10`, `Ti-6Al-4V`, F = 1 kN) | Direct 3-level AMG `C3D10` | Tip u<sub>z</sub> = **`1.688%`** *(Timoshenko)* | `rel_L2(u)` = **`0.000%`** | **PASS** |
| **04** | **2-Body Non-Conforming Frictional Contact** (`C3D8`, μ = 0.15, δ<sub>fit</sub> = 0.04 mm) | **Dual-Mortar Augmented Lagrangian** | p<sub>c</sub> = **`1.13%`**, σ<sub>rr</sub> **`0.47%`**, σ<sub>θθ</sub> **`2.82%`** | **`0.29%`** on p<sub>c</sub> (`82.70` vs. `82.46 MPa`), `L2(u)` **`3.42%`** | **PASS** |
| **05** | **Elastoplastic Thick-Walled Cylinder** (`C3D8`, `316L` `*PLASTIC` Voce, p<sub>i</sub> = 240 MPa) | **J2 Voce Newton-AMG** (`192/192` yielded, `PEEQ_max = 0.00773`) | *(Voce hardening)* | `L2(u)` **`0.335%`**, `L2(σ_vm)` **`0.047%`**, **`L2(PEEQ)` `0.354%`** | **PASS** |

---

## 5. Industrial `C3D10` CAD Parity Against CalculiX 2.21 (`scripts/crosscheck_ccx.py`)

Both exported industrial decks run cleanly in `/usr/bin/ccx 2.21` (`EXIT = 0`, `0` errors, `0` warnings) using identical boundary conditions, surfaces, loads, and standard `C3D10` node ordering:

| Benchmark (`C3D10`, Direct GPU AMG Path) | Metric | AXONPHYX (Quadro M4000) | CalculiX 2.21 (`SPOOLES`) | Relative `L2` Error | Nodal Corr. |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **01 — Hip Stem (`12,304` nodes, ISO 7206-4, elastic)** | Displacement \|u\|<sub>max</sub> | `0.87950 mm` | `0.87949 mm` | **`0.018%`** | `1.000000` |
| **01 — Hip Stem (interior, excl. BCs)** | Von Mises σ<sub>vm</sub> (p99) | `122.08 MPa` | `122.08 MPa` | **`0.077%`** | `1.000000` |
| **02 — Cooling Manifold (`14,945` nodes, 5 coupled steps)** | Temperature T<sub>max</sub> (t = 4.0 s) | `353.189 K` | `354.410 K` (−1.22 K) | **`0.570%`** *(on T − T₀)* | `0.999979` |
| **02 — Cooling Manifold (`ROBIN_WALL` + `COOLING_SLEEVE`)** | Displacement \|u\|<sub>max</sub> | `0.05169 mm` | `0.05089 mm` | **`1.690%`** | `0.999972` |
| **02 — Cooling Manifold (interior, excl. BCs)** | Von Mises σ<sub>vm</sub> (p99) | `95.55 MPa` | `95.52 MPa` | **`0.669%`** | `0.999905` |

### Measured Direct-Solver Runtimes & Linear Solver Context

Measured on the same workstation (NVIDIA Quadro M4000 8 GB vs. Ubuntu `/usr/bin/ccx 2.21`). Distribution `ccx 2.21` links **SPOOLES** and built-in PCG iterative solvers only (**PaStiX and PARDISO are not linked** — see Figure A above for the `5×` faster `PaStiX/MUMPS` break-even sensitivity):

| Benchmark (`C3D10`) | AXONPHYX Direct GPU AMG (Warm) | `ccx` `SPOOLES` (`OMP=1`) | `ccx` `SPOOLES` (`OMP=4`) | `ccx` `ITERATIVE SCALING` (`OMP=4`) | `ccx` `ITERATIVE CHOLESKY` (`OMP=4`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **01 — Hip Stem** (`12,304` nodes, 3 load steps) | `20.1–33.7 s` *(slower than `ccx`)* | `23.08 s` | **`13.97 s`** | `41.36 s` | `45.60 s` |
| **02 — Cooling Manifold** (`14,945` nodes, 5 coupled steps) | **`6.85 s`** | `105.92 s` | `63.97 s` | *Did not converge* | *Did not converge* |

<details>
<summary><strong>Click to inspect industrial demonstrator details, Mode-I NASGRO &amp; 1920×1080 cockpit captures</strong></summary>

#### Benchmark 1 — Orthopedic Hip Stem (`Ti-6Al-4V`, ISO 7206-4 Potting)
- **Provenance:** [Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723) (CC-BY-4.0, University of Navarra), `12,304` `C3D10` nodes (`7,073` elements).
- **Load & Regime:** Distal potting (`x ≤ −95 mm`), `3,469.7 N` `*CLOAD` on `HEAD_LOAD`, `Ti-6Al-4V` (`σ_y0 = 880 MPa`), elastic regime (`peak 198.8 MPa`, `D_max = 0`), `R_PDE,max = 0.0165`.
- **Post-Processed Mode-I NASGRO (`σ_1` neck `x ≥ −70 mm`):** `σ_cyc = 111.74 MPa` (`FE_NECK_MAX_PRINCIPAL_S1`), `K_I / K_Ic = 4.93 / 65.0 MPa√m`, `ΔK_app / ΔK_th = 4.44 / 2.85 MPa√m`, `da/dN = 8.53 × 10⁻⁷ mm/cycle`. Analytical taper fit estimate: `187.3 MPa` (not 2-body contact). OOD Verdict: `VERIFICATION_REQUIRED` (`d_spec = 177.02`, 95% bounds invalidated).
- **Artifacts:** [demos/01_medical_hip_morse_taper/](demos/01_medical_hip_morse_taper/)

![Hip Stem Step 1 — B-Rep Boundary Conditions](assets/screenshots/demo1_medical_taper_bc_pre.jpg)
![Hip Stem Step 2 — Z-Axis Cross-Section & OOD Audit](assets/screenshots/demo1_medical_taper_clipped.jpg)

#### Benchmark 2 — Data Center Direct-to-Chip Liquid Cooling Manifold (`316L`)
- **Provenance:** [Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks), `14,945` `C3D10` nodes (`7,903` elements).
- **Load & Regime:** `FLANGE_CLAMPED`, `15 MPa` `*DSLOAD` (`INNER_PRESSURE`), exact quadratic `T6` Robin convection on both wetted surfaces (`ROBIN_WALL` + `COOLING_SLEEVE`, `h = 6,500 W/m²·K`, `T_fluid = 355 K`, `t = 4.0 s`, 5 implicit steps), `α = 1.6 × 10⁻⁵ /K`, `R_PDE,max = 0.000497`.
- **Post-Processed Analytical Shrink-Fit Estimate:** `55.6 MPa` nominal (`δ_fit = 0.030 mm`, `u_r = +0.00854 mm`; analytical estimate only, not 2-body contact; OOD conformal sealing invalidated). OOD Verdict: `VERIFICATION_REQUIRED` (`d_spec = 165.57`).
- **Artifacts:** [demos/02_datacenter_liquid_manifold/](demos/02_datacenter_liquid_manifold/)

![Direct-to-Chip Manifold Step 1 — 6 B-Rep Boundary Groups](assets/screenshots/demo2_datacenter_manifold_bc_pre.jpg)
![Direct-to-Chip Manifold Step 2 — X-Axis Thermal Cross-Section & OOD Audit](assets/screenshots/demo2_datacenter_manifold_clipped.jpg)

</details>

Full workstation telemetry, isolated `T3` vs. `T6` Robin ablation, and `v0.1.0 → v0.3.0` analytical shrink-fit delta documentation are detailed in [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md) and [CHANGELOG.md](CHANGELOG.md).

---

## 6. Honest Scientific Boundaries & Interoperability

- **Numerical Verification Only (Phase 1 Complete):** All reports and datasets in this repository constitute automated **numerical verification** against `CalculiX 2.21` and closed-form analytical theory — **not** formal ASME V&V 40 certification and include **no experimental validation** yet (Phase 2 physical bench correlation via DIC and IR thermography is planned).
- **Monolithic CAD Demos vs. 2-Body Contact Suite:** Benchmarks 01 and 02 use single-body monolithic STEP meshes where interference pressures (`187.3 MPa`, `55.6 MPa`) are analytical estimates; AXONPHYX's genuine **3D Dual-Mortar Augmented Lagrangian 2-body frictional contact solver** is validated separately in **Verification Suite Case 04** (`0.29%` on `p_c` vs. `ccx *CONTACT PAIR`) and **OOD-1c / OOD-2c** (`0.10%` and `0.77%` vs. exact Lamé).
- **Zero Vendor Lock-In & Air-Gapped Sovereignty:** Runs 100% locally (`< 2.0 GiB` peak VRAM on an 8 GB workstation GPU, zero outbound network calls). Every simulation exports native CalculiX/Abaqus (`.inp`) and LS-DYNA (`.k`) decks signed with `SHA-256`. External open-source tools (`Gmsh`, `CalculiX`, `code_aster`) are invoked exclusively as independent subprocesses.

---

## 7. Evaluate AXONPHYX on Your Own Parametric `.step` Assembly

We run bounded **2-Week Air-Gapped Feasibility Sprints** (under mutual NDA) for engineering teams in:
- **Data Center Liquid Cooling** (cold plates, multi-port manifolds, `316L` / `CuCrZr` thermal-shock assemblies)
- **Implantable Medical Devices** (`Ti-6Al-4V` orthopedic / structural implants, ISO 7206-4 mechanical & fatigue verification)
- **Industrial Pressure & Thermal Equipment** (valves, heat exchangers, pressure vessels, `code_aster` / `CalculiX` workflows)

**Deliverables of a 2-week evaluation:** apple-to-apple CalculiX / `code_aster` parity report on your sanitized `.step` family, real `N*` break-even study on your design-sweep size, and SHA-256 signed `.inp` / `.k` verification decks.

- **Direct technical inquiry:** reach out via [GitHub Discussions / Issues](https://github.com/axonphyx/axonphyx/issues) or LinkedIn (`AXONPHYX`).

---

## Repository Contents

```text
.
├── README.md
├── CHANGELOG.md
├── LICENSE
├── assets/
│   ├── axonphyx-banner.png
│   ├── axonphyx-lockup.png
│   ├── axonphyx-mark.png
│   ├── screenshots/
│   │   ├── demo1_medical_taper_bc_pre.jpg
│   │   ├── demo1_medical_taper_clipped.jpg
│   │   ├── demo2_datacenter_manifold_bc_pre.jpg
│   │   └── demo2_datacenter_manifold_clipped.jpg
│   └── validation/
│       ├── fig1_id_calibration_and_parity_en.png
│       ├── fig2_ood_detection_and_multiphysics_parity_en.png
│       ├── fig3_fewshot_lora_adaptation_curves_en.png
│       └── fig4_pareto_amortized_compute_time_en.png
├── demos/
│   ├── SHA256SUMS.txt
│   ├── AUDIT_BENCHMARKS.md
│   ├── 01_medical_hip_morse_taper/
│   ├── 02_datacenter_liquid_manifold/
│   ├── 03_verification_suite/
│   └── 04_blind_validation/
│       ├── README.md
│       ├── id_datacenter_results.json
│       ├── ood_multiphysics_results.json
│       ├── fewshot_lora_results.json
│       ├── split_manifest_id_datacenter.json
│       └── split_manifest_fewshot_cucrzr.json
└── scripts/
    ├── verify_benchmarks.py
    ├── crosscheck_ccx.py
    └── verify_analytical_benchmarks.py
```

*This public showcase repository distributes verifiable benchmark decks, sealed live AXONPHYX output arrays, numerical audit reports, brand graphics, and read-only verification scripts only. No proprietary solver source code, compiled binaries, or neural model weights are distributed here.*
