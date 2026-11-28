![AXONPHYX Banner](assets/axonphyx-banner.png)

# AXONPHYX

**GPU-accelerated 3D thermomechanical FEA (`C3D10` / `C3D8`), out-of-domain guardrails, and CalculiX-verified benchmarks.**

This repository publishes the official AXONPHYX brand assets, live `1920×1080` cockpit captures, SHA-256 verified finite element decks (`.inp`, `.k`), live AXONPHYX output arrays, numerical verification reports, and standalone verification scripts covering **two industrial 3D `C3D10` CAD benchmarks** plus a **5-case verification suite** (three closed-form analytical benchmarks, a 2-body non-conforming frictional contact benchmark, and a real elastoplastic `PEEQ > 0` benchmark). Every mesh, field array, residual, and cross-check number reported below comes from live solver execution without synthetic overrides.

---

## Core Capabilities & Honest Scope

- **Direct GPU Physics Solver (OOD Path) vs. Neural Surrogate (In-Domain Path):** On complex industrial CAD assemblies flagged out-of-domain (`VERIFICATION_REQUIRED`), AXONPHYX **does not rely on a neural surrogate** — it executes its **direct GPU matrix-free 3-level algebraic multigrid (AMG) finite element solver** (3D elasticity, J2 Voce elastoplasticity, 3D Dual-Mortar Augmented Lagrangian frictional contact, and quadratic `T6` Robin transient heat conduction). Surrogate 95% conformal prediction intervals apply **strictly in-domain**; on every OOD case, exchangeability is violated and all conformal guarantees are explicitly **invalidated** (`INVALIDATED_OOD_NO_GUARANTEE`).
- **Numerical Verification Only (Not Experimental Certification):** All reports are automated numerical verification audits against CalculiX 2.21 and closed-form solutions — **not** formal ASME V&V 40 certifications and include **no experimental validation**.
- **Closed-Loop Active Learning (OOD → Reference FEA → LoRA):** Out-of-domain cases can dispatch an independent CalculiX / `code_aster` reference solve followed by continuous low-rank (LoRA) adapter updates. Samples used for LoRA adaptation are strictly excluded from the held-out conformal calibration split (`n = 50`).
- **Verifiable CAE Interoperability:** Exported `.inp` (CalculiX / Abaqus) and `.k` (LS-DYNA) decks use standard `C3D10` / `C3D8` node ordering, facial `*SURFACE` / `*DSLOAD` / `*FILM` cards, `*CLOAD` vectors, `*PLASTIC` Voce tables, `*CONTACT PAIR` interfaces, and coupled thermal-displacement steps — verified directly in CalculiX 2.21 (`EXIT = 0`, zero errors, zero warnings).
- **Important Modeling Boundary (Monolithic CAD Demos vs. 2-Body Contact Suite):** Benchmarks 01 and 02 use single-body monolithic STEP meshes; their CalculiX cross-checks validate the **3D volumetric mechanical and coupled transient thermal `C3D10` fields**, while contact pressures reported in their UI (`187.3 MPa` hip, `55.6 MPa` manifold) are **post-processed analytical interference-fit estimates**, not nonlinear 2-body contact solves. AXONPHYX's genuine **3D Dual-Mortar Augmented Lagrangian 2-body frictional contact solver** (`μ = 0.15`) is validated separately on a true non-conforming 2-body assembly against CalculiX `*CONTACT PAIR, TYPE=SURFACE TO SURFACE` in **Verification Suite Case 04** (`0.29%` contact pressure parity).
- **Air-Gapped Workstation Footprint:** Runs 100% locally in compiled native binaries (`< 2.0 GiB` peak VRAM on an 8 GB NVIDIA Quadro M4000, `~12.5 MiB` WebGL1 3D viewport, zero outbound network requests).

---

## 1. Live AXONPHYX Verification Suite (`scripts/verify_analytical_benchmarks.py`)

All 5 benchmarks in [demos/03_verification_suite/](demos/03_verification_suite/) publish **both** the exact `.inp` deck and **live AXONPHYX solver outputs** (`*_axonphyx.json`). Running `python3 scripts/verify_analytical_benchmarks.py` executes `/usr/bin/ccx 2.21` live on each deck and verifies **AXONPHYX directly against exact closed-form theory and CalculiX 2.21**:

| Case | Verification Benchmark | AXONPHYX Solver Executed | AXONPHYX vs. Exact Theory | AXONPHYX vs. CalculiX 2.21 | Status |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **01** | **Thick-Walled Lamé Cylinder** (`C3D8`, `316L`, p<sub>i</sub> = 100 MPa) | Direct 3-level AMG PCG | `rel_L2(u_r)` = **`0.168%`** | `rel_L2(u)` = **`0.000%`** | **PASS** |
| **02** | **1D Semi-Infinite Robin `erfc`** (`C3D8`, `316L`, t = 4.0 s) | Direct Scalar AMG Euler | `rel_L2(T − T₀)` = **`0.430%`** | `rel_L2(T − T₀)` = **`0.000%`** | **PASS** |
| **03** | **3D Cantilever Beam** (`C3D10`, `Ti-6Al-4V`, F = 1 kN) | Direct 3-level AMG `C3D10` | Tip u<sub>z</sub> = **`1.688%`** *(Timoshenko)* | `rel_L2(u)` = **`0.000%`** | **PASS** |
| **04** | **2-Body Non-Conforming Frictional Contact** (`C3D8`, μ = 0.15, δ<sub>fit</sub> = 0.04 mm) | **Dual-Mortar Augmented Lagrangian** | p<sub>c</sub> = **`1.13%`**, σ<sub>rr</sub> **`0.47%`**, σ<sub>θθ</sub> **`2.82%`** | **`0.29%`** on p<sub>c</sub> (`82.70` vs. `82.46 MPa`), `L2(u)` **`3.42%`** | **PASS** |
| **05** | **Elastoplastic Thick-Walled Cylinder** (`C3D8`, `316L` `*PLASTIC` Voce, p<sub>i</sub> = 240 MPa) | **J2 Voce Newton-AMG** (`192/192` yielded, `PEEQ_max = 0.00773`) | *(Voce hardening)* | `L2(u)` **`0.335%`**, `L2(σ_vm)` **`0.047%`**, **`L2(PEEQ)` `0.354%`** | **PASS** |

---

## 2. Industrial `C3D10` CAD Parity Against CalculiX 2.21 (`scripts/crosscheck_ccx.py`)

Both exported industrial decks run cleanly in `/usr/bin/ccx 2.21` (`EXIT = 0`, `0` errors, `0` warnings) with identical boundary conditions, loads, and material parameters. Comparisons evaluate the **same nodal quantities** (`u`, `T − T₀`, and nodal element-averaged interior `σ_vm`):

| Benchmark (`C3D10`, Direct GPU AMG Path) | Metric | AXONPHYX (Quadro M4000) | CalculiX 2.21 (`SPOOLES`) | Relative `L2` Error | Nodal Corr. |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **01 — Hip Stem (`12,304` nodes, elastic regime)** | Displacement \|u\|<sub>max</sub> | `0.87950 mm` | `0.87949 mm` | **`0.018%`** | `1.000000` |
| **01 — Hip Stem (interior, excl. BCs)** | Von Mises σ<sub>vm</sub> (p99) | `122.08 MPa` | `122.08 MPa` | **`0.077%`** | `1.000000` |
| **02 — Cooling Manifold (`14,945` nodes, coupled 5-step)** | Temperature T<sub>max</sub> (t = 4.0 s) | `353.189 K` | `354.410 K` (−1.22 K) | **`0.570%`** *(on T − T₀)* | `0.999979` |
| **02 — Cooling Manifold (`ROBIN_WALL` + `COOLING_SLEEVE`)** | Displacement \|u\|<sub>max</sub> | `0.05169 mm` | `0.05089 mm` | **`1.690%`** | `0.999972` |
| **02 — Cooling Manifold (interior, excl. BCs)** | Von Mises σ<sub>vm</sub> (p99) | `95.55 MPa` | `95.52 MPa` | **`0.669%`** | `0.999905` |

### Measured Execution Times & CalculiX Linear Solver Context

All timings below are measured on the same workstation (NVIDIA Quadro M4000 8 GB vs. Ubuntu `/usr/bin/ccx 2.21`). Note that the distribution `ccx 2.21` binary links **SPOOLES** and built-in PCG iterative solvers only — **PaStiX and PARDISO are not linked** (`*ERROR: PASTIX/PARDISO library is not linked`), so the `ccx` timings below should not be extrapolated as a speedup against PaStiX/PARDISO on modern multi-core CPUs:

| Benchmark (`C3D10`) | AXONPHYX Direct GPU AMG (Warm) | `ccx` `SPOOLES` (`OMP=1`) | `ccx` `SPOOLES` (`OMP=4`) | `ccx` `ITERATIVE SCALING` (`OMP=4`) | `ccx` `ITERATIVE CHOLESKY` (`OMP=4`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **01 — Hip Stem** (`12,304` nodes, 3 load steps) | `20.1–33.7 s` *(slower than `ccx`)* | `23.08 s` | **`13.97 s`** | `41.36 s` | `45.60 s` |
| **02 — Cooling Manifold** (`14,945` nodes, 5 coupled steps) | **`6.85 s`** | `105.92 s` | `63.97 s` | *Did not converge* | *Did not converge* |

Full workstation telemetry, isolated `T3` vs. `T6` Robin ablation, and `v0.1.0 → v0.3.0` analytical shrink-fit delta documentation (`40.1 → 55.6 MPa`) are detailed in [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md) and [CHANGELOG.md](CHANGELOG.md).

---

## 3. Public Industrial Demonstrators

### Benchmark 1 — Orthopedic Hip Stem (Ti-6Al-4V, ISO 7206-4 Potting)

- **Upstream CAD provenance:** [Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723) (CC-BY-4.0, University of Navarra), meshed to **12,304** quadratic `C3D10` nodes (**7,073** elements, h<sub>max</sub> = 1.0 mm).
- **Loading & boundary conditions (identical in AXONPHYX and `.inp`):** Distal stem potted per ISO 7206-4 (`STEM_POTTED_ISO`, x ≤ −95 mm, 1,356 nodes fixed), physiological severe gait / stair-climbing resultant load (`3,469.7 N` along `[−0.76, −0.65, 0]` distributed over `HEAD_LOAD` via `*CLOAD`, ~4.5× BW), `Ti-6Al-4V` (`E = 113.8 GPa`, `ν = 0.342`, `σ_y0 = 880 MPa`). Because peak stress (`198.8 MPa`) remains well below `880 MPa`, this assembly stays in the **elastic regime** (`D_max = 0`); active J2 elastoplasticity (`PEEQ > 0`) is verified separately in Verification Suite Case 05.
- **Verified volumetric outputs:** `rel_L2(u) = 0.018%` (`0.87950` vs. `0.87949 mm` in `ccx`), `rel_L2(σ_vm) = 0.077%` (`p99 = 122.08` vs. `122.08 MPa`, global peak `198.8 MPa`), internal weak residual `R_PDE,max = 0.0165`.
- **Post-processed Mode-I fracture & analytical fit estimates:** NASGRO evaluation driven by **maximum principal tensile stress `σ_1`** in the lateral femoral neck (`x ≥ −70 mm`, 25 mm clear of ISO potting and excluding the head load patch): `σ_cyc = 111.74 MPa` (`FE_NECK_MAX_PRINCIPAL_S1`, element-averaged nodal projection; `ccx` surface extrapolation `132.44 MPa`), `a = 0.8 mm`, `c = 1.5 mm`, `R = 0.10` → `K_I / K_Ic = 4.93 / 65.0 MPa√m`, `ΔK_app / ΔK_th(R) = 4.44 / 2.85 MPa√m`, `da/dN = 8.53 × 10⁻⁷ mm/cycle`. Analytical taper interference estimate: `187.3 MPa` (not a 2-body contact solve). Verdict: `VERIFICATION_REQUIRED` (OOD — all 95% conformal bounds explicitly invalidated).
- **Artifacts:** [demos/01_medical_hip_morse_taper/](demos/01_medical_hip_morse_taper/) (`.inp`, `.k`, numerical audit report).

![Hip Stem Step 1 — B-Rep Boundary Conditions](assets/screenshots/demo1_medical_taper_bc_pre.jpg)

![Hip Stem Step 2 — Z-Axis Cross-Section & OOD Audit](assets/screenshots/demo1_medical_taper_clipped.jpg)

---

### Benchmark 2 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

- **Upstream CAD provenance:** Multi-port flanged manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)), meshed to **14,945** quadratic `C3D10` nodes (**7,903** elements, h<sub>max</sub> = 1.2 mm with 0.4 mm local port refinement).
- **Loading & boundary conditions (identical in AXONPHYX and `.inp`):** Bolted flanges clamped (`FLANGE_CLAMPED`, 852 faces), internal coolant pressure (`INNER_PRESSURE`, 15 MPa via `*DSLOAD`), forced liquid convection on the **2 wetted Robin surfaces** (`ROBIN_WALL` + `COOLING_SLEEVE`, h = 6,500 W/m²·K, T<sub>fluid</sub> = 355 K, T<sub>0</sub> = 293 K, t = 4.0 s, 5 implicit steps) with `316L` linear thermal expansion (`α = 1.6 × 10⁻⁵ /K`).
- **Verified volumetric outputs:** `rel_L2(T − T₀) = 0.570%` (`T_max = 353.19 K` vs. `354.41 K`, corr = `0.999979`), `rel_L2(u) = 1.690%` (`0.0517` vs. `0.0509 mm`, corr = `0.999972`), interior `rel_L2(σ_vm) = 0.669%` (`p99 = 95.55` vs. `95.52 MPa`, global peak `133.6 MPa`), `R_PDE,max = 0.000497`.
- **Post-processed analytical shrink-fit estimate:** Analytical Lamé interference estimate on `SHRINK_CONTACT` (`p_c = k_n · (δ_fit + u_r)`, `k_n = 1,442.54 MPa/mm`, `δ_fit = 0.030 mm`, mean radial thermal expansion `u_r = +0.00854 mm`): **`55.6 MPa`** nominal (**analytical estimate only**, not a 2-body contact solve; OOD — no 95% conformal sealing guarantee issued; see [CHANGELOG.md](CHANGELOG.md) for the exact `40.1 → 55.6 MPa` thermal-expansion delta vs. `v0.1.0`). Verdict: `VERIFICATION_REQUIRED`.
- **Artifacts:** [demos/02_datacenter_liquid_manifold/](demos/02_datacenter_liquid_manifold/) (`.inp`, `.k`, numerical audit report).

![Direct-to-Chip Manifold Step 1 — 6 B-Rep Boundary Groups](assets/screenshots/demo2_datacenter_manifold_bc_pre.jpg)

![Direct-to-Chip Manifold Step 2 — X-Axis Thermal Cross-Section & OOD Audit](assets/screenshots/demo2_datacenter_manifold_clipped.jpg)

---

## Independent Verification (Python 3 stdlib + CalculiX `ccx`)

1. **Verify SHA-256 checksums and parse all exported `.inp` / `.k` decks (no solver required):**
```bash
python3 scripts/verify_benchmarks.py
cd demos && sha256sum -c SHA256SUMS.txt
```

2. **Verify all 5 live AXONPHYX benchmarks (3 analytical + 2-body frictional contact + elastoplastic `PEEQ > 0`) against exact theory and CalculiX 2.21:**
```bash
python3 scripts/verify_analytical_benchmarks.py
```

3. **Reproduce the live CalculiX 2.21 apple-to-apple cross-check on both industrial `C3D10` CAD decks (`< 5%` L2 gate):**
```bash
python3 scripts/crosscheck_ccx.py
```

4. **Run any exported `.inp` deck manually in CalculiX (`ccx`) or Abaqus:**
```bash
cd demos/01_medical_hip_morse_taper && ccx medical_hip_stem_taper
cd demos/02_datacenter_liquid_manifold && ccx datacenter_liquid_manifold
cd demos/03_verification_suite && ccx 04_shrink_fit_2body_contact && ccx 05_elastoplastic_lame_316l
```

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
│   └── screenshots/
│       ├── demo1_medical_taper_bc_pre.jpg
│       ├── demo1_medical_taper_clipped.jpg
│       ├── demo2_datacenter_manifold_bc_pre.jpg
│       └── demo2_datacenter_manifold_clipped.jpg
├── demos/
│   ├── SHA256SUMS.txt
│   ├── AUDIT_BENCHMARKS.md
│   ├── 01_medical_hip_morse_taper/
│   │   ├── README.md
│   │   ├── medical_hip_stem_taper.inp
│   │   ├── medical_hip_stem_taper.k
│   │   └── certificate_medical_hip_stem_taper.md
│   ├── 02_datacenter_liquid_manifold/
│   │   ├── README.md
│   │   ├── datacenter_liquid_manifold.inp
│   │   ├── datacenter_liquid_manifold.k
│   │   └── certificate_datacenter_liquid_manifold.md
│   └── 03_verification_suite/
│       ├── README.md
│       ├── 01_lame_elastic_316l.{inp,_axonphyx.json}
│       ├── 02_robin_1d_erfc_316l.{inp,_axonphyx.json}
│       ├── 03_cantilever_timoshenko_c3d10.{inp,_axonphyx.json}
│       ├── 04_shrink_fit_2body_contact.{inp,_axonphyx.json}
│       └── 05_elastoplastic_lame_316l.{inp,_axonphyx.json}
└── scripts/
    ├── verify_benchmarks.py
    ├── crosscheck_ccx.py
    └── verify_analytical_benchmarks.py
```

This showcase repository contains public benchmark decks, live AXONPHYX verification output arrays, numerical verification reports, brand graphics, and read-only verification scripts only. No proprietary solver source code, compiled binaries, or model weights are distributed here.
