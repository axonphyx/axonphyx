![AXONPHYX Banner](assets/axonphyx-banner.png)

# AXONPHYX

**High-speed 3D thermomechanical screening with weak PDE residual checks, out-of-domain guardrails, and CalculiX-verified `C3D10` decks.**

This repository publishes the official AXONPHYX brand assets, live `1920×1080` cockpit captures, SHA-256 verified finite element decks (`.inp`, `.k`), numerical verification reports, and standalone verification scripts for two industrial 3D `C3D10` benchmark assemblies plus three closed-form analytical benchmarks. Every mesh, field array, residual, and cross-check number reported below comes from live solver execution without synthetic overrides.

---

## Core Capabilities & Honest Scope

- **3D Coupled Mechanics (`C3D10`):** Matrix-free 3-level algebraic multigrid (AMG) projection for 3D elasticity/elastoplasticity, quadratic `T6` Robin transient heat conduction, ductile damage evaluation (D ∈ [0, 0.995]), and NASGRO fatigue crack growth evaluation (K<sub>I</sub> / K<sub>Ic</sub>, ΔK<sub>app</sub> vs. ΔK<sub>th</sub>(R), da/dN in `mm/cycle`).
- **Equilibrium & Out-of-Domain (OOD) Guardrails:** Every solve reports the normalized weak equilibrium residual R<sub>PDE</sub> = ||r<sub>weak</sub>||<sub>2</sub> / ||f<sub>ext</sub>||<sub>2</sub> (internal screening limit `0.05`, ~10× looser than Abaqus's `0.005` default; high-precision runs below converge to `0.0149` and `0.000497`). Surrogate 95% conformal intervals apply **only in-domain**; when a complex B-Rep assembly is flagged `VERIFICATION_REQUIRED` (OOD — exchangeability violated, direct AMG physics path executed), all surrogate conformal guarantees are explicitly **invalidated** (`INVALIDATED_OOD_NO_GUARANTEE`). Reports are automated numerical verification audits — **not** formal ASME V&V 40 certifications and include no experimental validation.
- **Closed-Loop Active Learning (OOD → Reference FEA → LoRA):** Out-of-domain cases can dispatch an independent CalculiX / `code_aster` reference solve followed by continuous low-rank (LoRA) adapter updates. Samples used for LoRA adaptation are strictly excluded from the held-out conformal calibration split (`n = 50`).
- **Verifiable CAE Interoperability:** Exported `.inp` (CalculiX / Abaqus) and `.k` (LS-DYNA) decks use standard `C3D10` node ordering, facial `*SURFACE` / `*DSLOAD` / `*FILM` cards, `*CLOAD` vectors, and coupled thermal-displacement steps — verified directly in CalculiX 2.21 (`EXIT = 0`, zero errors, zero warnings) via `scripts/crosscheck_ccx.py`.
- **Important Modeling Boundary (Monolithic Meshes):** Both public CAD meshes are single-body monolithic meshes. Therefore, the CalculiX cross-checks validate the **3D volumetric mechanical and coupled transient thermal `C3D10` fields** (plus `*PLASTIC` Voce on Benchmark 01). Contact pressures reported in the UI (`p_c` for taper interference and shrink-fit) are **analytical interference-fit estimates** (Lamé / conical fit), **not** nonlinear 2-body contact solves, and carry no 95% conformal sealing guarantee on OOD cases.
- **Air-Gapped Workstation Footprint:** Runs 100% locally in compiled native binaries (`< 1.9 GiB` peak VRAM on an 8 GB NVIDIA Quadro M4000, `~12.5 MiB` WebGL1 3D viewport, zero outbound network requests).

---

## Verified Parity Against CalculiX 2.21 (`scripts/crosscheck_ccx.py`)

Both exported decks run cleanly in `/usr/bin/ccx 2.21` (`EXIT = 0`, `0` errors, `0` warnings) with identical boundary conditions, loads, and material parameters. Comparisons use the **same nodal quantities** (nodal `u`, nodal `T − T₀`, and nodal element-averaged interior `σ_vm` excluding clamped boundary singularities):

| Benchmark (`C3D10`) | Metric | AXONPHYX (Quadro M4000) | CalculiX 2.21 (`OMP=4`) | Relative `L2` Error | Nodal Corr. |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **01 — Hip Stem (`12,304` nodes, `*PLASTIC` Voce)** | Displacement \|u\|<sub>max</sub> | `0.87950 mm` | `0.87949 mm` | **`0.011%`** | `1.000000` |
| **01 — Hip Stem (interior, excl. BCs)** | Von Mises σ<sub>vm</sub> (p99) | `122.08 MPa` | `122.08 MPa` | **`0.038%`** | `1.000000` |
| **02 — Cooling Manifold (`14,945` nodes, coupled 5-step)** | Temperature T<sub>max</sub> (t = 4.0 s) | `353.189 K` | `354.410 K` (−1.22 K) | **`0.570%`** *(on T − T₀)* | `0.999979` |
| **02 — Cooling Manifold (`ROBIN_WALL` + `COOLING_SLEEVE`)** | Displacement \|u\|<sub>max</sub> | `0.05169 mm` | `0.05089 mm` | **`1.690%`** | `0.999972` |
| **02 — Cooling Manifold (interior, excl. BCs)** | Von Mises σ<sub>vm</sub> (p99) | `95.55 MPa` | `95.52 MPa` | **`0.669%`** | `0.999905` |

### Measured Execution Times (Quadro M4000 8 GB, `C3D10`)

| Benchmark | STEP Import + `C3D10` Meshing | AXONPHYX Solve (Warm GPU) | CalculiX 2.21 (`OMP=4`) | Scope Compared |
| :--- | :---: | :---: | :---: | :--- |
| **01 — Hip Morse Taper** (`12,304` nodes, 3-step coupled AMG) | `2.39 s` cold (`0.03 s` cached) | `20.12 s` *(tight `rw_tol = 2e-3`, 3 load steps)* | `14.08 s` (`*STATIC` + `*PLASTIC`) | Volumetric elastoplasticity (`D = 0`) |
| **02 — Liquid Cooling Manifold** (`14,945` nodes, 5-step coupled) | `~3 s` cold (`< 0.05 s` cached) | **`6.85 s`** *(`R_PDE = 0.000497`)* | `63.83 s` (`*COUPLED TEMP-DISP`, 5 steps) | Coupled thermoelasticity + Robin `T6` |

Full workstation telemetry and isolated diagnostics (including `T3` vs. `T6` Robin quadrature ablation) are documented in [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md).

---

## Public Benchmark Demonstrators

### Benchmark 1 — Orthopedic Hip Stem (Ti-6Al-4V, ISO 7206-4 Potting)

- **Upstream CAD provenance:** [Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723) (CC-BY-4.0, University of Navarra), meshed to **12,304** quadratic `C3D10` nodes (**7,073** elements, h<sub>max</sub> = 1.0 mm).
- **Loading & boundary conditions (identical in AXONPHYX and `.inp`):** Distal stem potted per ISO 7206-4 (`STEM_POTTED_ISO`, x ≤ −95 mm, 1,356 nodes fixed), physiological severe gait / stair-climbing resultant load (`3.47 kN` along `[−0.76, −0.65, 0]` distributed over `HEAD_LOAD` via `*CLOAD`, ~4.5× BW), `Ti-6Al-4V` Voce elastoplasticity (`*PLASTIC`, σ<sub>y0</sub> = 880 MPa).
- **Verified volumetric outputs:** R<sub>PDE,max</sub> = `0.0149`, \|u\|<sub>max</sub> = `0.8795 mm` (`0.011%` L2 vs. `ccx`), interior p99 σ<sub>vm</sub> = `122.08 MPa` (`0.038%` L2 vs. `ccx`, global peak `198.8 MPa` at potting transition), ductile damage D<sub>max</sub> = `0.0000` (elastic regime, σ ≪ 880 MPa).
- **Post-processed fracture & analytical fit estimates:** NASGRO evaluation driven by FE neck stress σ<sub>cyc</sub> = `132.37 MPa` (p99.5 outside potting, a = 0.8 mm, c = 1.5 mm, R = 0.10): K<sub>I</sub> / K<sub>Ic</sub> = `5.85 / 65.0 MPa√m`, ΔK<sub>app</sub> / ΔK<sub>th</sub>(R) = `5.26 / 2.85 MPa√m`, da/dN = `1.68 × 10⁻⁶ mm/cycle`. Analytical taper interference pressure estimate: `187.3 MPa` (not a 2-body nonlinear contact solve). Verdict: `VERIFICATION_REQUIRED` (OOD — all 95% conformal bounds explicitly invalidated).
- **Artifacts:** [demos/01_medical_hip_morse_taper/](demos/01_medical_hip_morse_taper/) (`.inp`, `.k`, numerical audit report).

![Hip Stem Step 1 — B-Rep Boundary Conditions](assets/screenshots/demo1_medical_taper_bc_pre.jpg)

![Hip Stem Step 2 — Z-Axis Cross-Section & OOD Audit](assets/screenshots/demo1_medical_taper_clipped.jpg)

---

### Benchmark 2 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

- **Upstream CAD provenance:** Multi-port flanged manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)), meshed to **14,945** quadratic `C3D10` nodes (**7,903** elements, h<sub>max</sub> = 1.2 mm with 0.4 mm local port refinement).
- **Loading & boundary conditions (identical in AXONPHYX and `.inp`):** Bolted flanges clamped (`FLANGE_CLAMPED`, 852 faces), internal coolant pressure (`INNER_PRESSURE`, 15 MPa via `*DSLOAD`), forced liquid convection on the **2 wetted Robin surfaces** (`ROBIN_WALL` + `COOLING_SLEEVE`, h = 6,500 W/m²·K, T<sub>fluid</sub> = 355 K, T<sub>0</sub> = 293 K, t = 4.0 s, 5 implicit steps) with `316L` linear thermal expansion (α = 1.6 × 10⁻⁵ /K).
- **Verified volumetric outputs:** R<sub>PDE,max</sub> = `0.000497` (`6.85 s` GPU vs. `63.83 s` `ccx`), peak wall temperature T<sub>max</sub> = `353.2 K` vs. `354.4 K` (`0.570%` L2 error on T − T₀, corr = `0.999979`), \|u\|<sub>max</sub> = `0.0517 mm` (`1.690%` L2 vs. `ccx`), interior p99 σ<sub>vm</sub> = `95.55 MPa` (`0.669%` L2 vs. `ccx`, global peak `133.6 MPa`).
- **Post-processed analytical shrink-fit estimate:** Analytical Lamé interference pressure estimate on `SHRINK_CONTACT` (δ<sub>fit</sub> = 0.030 mm): `55.6 MPa` nominal (**analytical estimate only**, not a nonlinear 2-body contact solve; OOD — no 95% conformal sealing guarantee issued). Verdict: `VERIFICATION_REQUIRED` (OOD — all 95% conformal bounds explicitly invalidated).
- **Artifacts:** [demos/02_datacenter_liquid_manifold/](demos/02_datacenter_liquid_manifold/) (`.inp`, `.k`, numerical audit report).

![Direct-to-Chip Manifold Step 1 — 6 B-Rep Boundary Groups](assets/screenshots/demo2_datacenter_manifold_bc_pre.jpg)

![Direct-to-Chip Manifold Step 2 — X-Axis Thermal Cross-Section & OOD Audit](assets/screenshots/demo2_datacenter_manifold_clipped.jpg)

---

## Independent Verification (Python 3 stdlib + CalculiX `ccx`)

1. **Verify SHA-256 checksums and parse exported `C3D10` decks (no solver required):**
```bash
python3 scripts/verify_benchmarks.py
cd demos && sha256sum -c SHA256SUMS.txt
```

2. **Reproduce the live CalculiX 2.21 apple-to-apple cross-check on both public decks (`< 5%` L2 gate):**
```bash
python3 scripts/crosscheck_ccx.py
```

3. **Run the 3 closed-form analytical verification benchmarks against CalculiX 2.21** (thick-walled Lamé cylinder `0.168%` L2, 1D semi-infinite Robin `erfc` conduction `0.430%` L2 on T − T₀, Timoshenko cantilever beam `1.762%`):
```bash
python3 scripts/verify_analytical_benchmarks.py
```

4. **Run either exported `.inp` deck manually in CalculiX (`ccx`) or Abaqus:**
```bash
cd demos/01_medical_hip_morse_taper && ccx medical_hip_stem_taper
cd demos/02_datacenter_liquid_manifold && ccx datacenter_liquid_manifold
```

---

## Repository Contents

```text
.
├── README.md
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
│   └── 02_datacenter_liquid_manifold/
│       ├── README.md
│       ├── datacenter_liquid_manifold.inp
│       ├── datacenter_liquid_manifold.k
│       └── certificate_datacenter_liquid_manifold.md
└── scripts/
    ├── verify_benchmarks.py
    ├── crosscheck_ccx.py
    └── verify_analytical_benchmarks.py
```

This showcase repository contains public benchmark decks, numerical verification reports, brand graphics, and read-only verification scripts only. No proprietary solver source code, compiled binaries, or model weights are distributed here.
