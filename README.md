![AXONPHYX Banner](assets/axonphyx-banner.png)

# AXONPHYX

**High-speed 3D nonlinear thermomechanical solver with physics-residual verification and ASME V&V 40 conformal uncertainty bounds.**

This repository publishes the official AXONPHYX brand assets, live cockpit benchmark captures, and SHA-256 verified finite element decks (`.inp`, `.k`) and V&V audit certificates for two industrial 3D `C3D10` benchmark assemblies. Every mesh, field value, residual, and conformal interval reported here comes from live solver execution without synthetic overrides.

---

## Core Capabilities

- **3D Nonlinear Mechanics:** Elastoplasticity (isotropic Voce and Chaboche kinematic hardening with Bauschinger effect), large-sliding frictional contact (δ<sub>fit</sub>, μ, micro-slip s<sub>slip</sub>), transient heat conduction with Robin convective boundaries (h, T<sub>wall</sub>), ductile damage (D ∈ [0, 0.995]), and NASGRO fracture criteria (K<sub>I</sub> / K<sub>Ic</sub>, applied ΔK<sub>app</sub> vs. ΔK<sub>th</sub>(R)).
- **Credibility & UQ Guardrails (ASME V&V 40):** Every solve enforces an internal weak equilibrium residual limit (R<sub>PDE</sub> ≤ 0.05) and outputs physically clamped 95% conformal prediction intervals (ŷ ± q<sub>95%</sub>, evaluated on a held-out split `n = 50`). Out-of-domain geometries trigger an explicit `VERIFICATION_REQUIRED` flag instead of silent extrapolation.
- **Closed-Loop Active Learning (OOD → Reference FEA → LoRA):** When a case is flagged `VERIFICATION_REQUIRED` (out-of-domain geometry or loading), the engine can automatically dispatch an independent CalculiX / `code_aster` reference run and perform continuous low-rank (LoRA) weight adaptation. Samples used for LoRA adaptation are strictly excluded from the held-out conformal calibration split (`n = 50`) to preserve exchangeability.
- **Native CAE Interoperability:** Bidirectional `.inp` (CalculiX / Abaqus) and `.k` (LS-DYNA) I/O with standard `C3D10` node ordering, facial `*SURFACE` / `*DSLOAD` / `*FILM` cards, and coupled thermal-displacement steps verified directly in CalculiX 2.21 (`EXIT = 0`, zero errors/warnings).
- **Air-Gapped Workstation Footprint:** Runs 100% locally in compiled native binaries (`< 1.4 GiB` peak VRAM on an 8 GB NVIDIA Quadro M4000, `~12.5 MiB` WebGL1 3D viewport, zero outbound network requests).

---

## Measured Execution Times (Quadro M4000 8 GB, `C3D10`)

Both public demonstrators use complex multi-surface B-Rep geometries outside the cylindrical calibration envelope (`VERIFICATION_REQUIRED`), so the solver executes the full nonlinear 3D multigrid projection rather than a single in-domain neural pass:

| Benchmark | STEP Import + `C3D10` Meshing | AXONPHYX Solve (Cold JIT) | AXONPHYX Solve (Warm) | Independent `ccx 2.21` (`OMP=4`) |
| :--- | :---: | :---: | :---: | :---: |
| **01 — Hip Morse Taper** (`12,304` nodes, `7,073` `C3D10`, 3-step coupled damage) | `2.39 s` cold (`0.03 s` cached) | `13.38 s` | `7.06 – 9.23 s` (`8.78 s` in capture) | `2.55 s` (`*STATIC`, `EXIT = 0`) |
| **02 — Liquid Cooling Manifold** (`14,945` nodes, `7,903` `C3D10`, 5-step transient thermal + mechanical) | `~3 s` cold (`< 0.05 s` cached) | `31.92 s` | `~27.2 s` (`27.19 s` in capture) | `47.77 s` (`*COUPLED TEMP-DISP`, `EXIT = 0`) |

- **Benchmark 01 end-to-end (cold STEP import + meshing + warm solve):** `~9.5 – 11.7 s` (`~15.8 s` first run after cold start). Full workstation telemetry and cross-check details are recorded in [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md).

---

## Public Benchmark Demonstrators

### Benchmark 1 — Orthopedic Hip Stem Morse Taper (Ti-6Al-4V)

- **Upstream CAD provenance:** [Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723) (CC-BY-4.0, University of Navarra), meshed to **12,304** quadratic `C3D10` nodes (**7,073** elements, h<sub>max</sub> = 1.0 mm at the taper interface).
- **Loading & boundary conditions:** Distal stem fixed (`STEM_FIXED`), conical frictional contact (`TAPER_SLAVE` / `TAPER_MASTER`, δ<sub>fit</sub> = 0.025 mm, μ = 0.20), physiological severe gait / stair-climbing head load (`HEAD_LOAD`, 45 MPa / 3.47 kN resultant, ~4.5× BW), postulated surface flaw (a = 0.8 mm, c = 1.5 mm, σ<sub>cyc</sub> = 260 MPa, R = 0.10).
- **Verified outputs:** R<sub>PDE,max</sub> = 0.0112 (< 0.05), σ<sub>vm,max</sub> = 148.6 MPa, conical contact pressure p<sub>c</sub> = 181.3 MPa with tangential micro-slip s<sub>slip</sub> = 49.7 µm, ductile damage D<sub>max</sub> = 0.0000 (95% clamped interval [0.0000, 0.0048], normalized half-width 4.80%), K<sub>I</sub> / K<sub>Ic</sub> = 11.5 / 65.0 MPa√m, ΔK<sub>app</sub> / ΔK<sub>th</sub> = 10.33 / 2.85 MPa√m, verdict `VERIFICATION_REQUIRED` (out-of-domain geometry guard active).
- **Artifacts:** [demos/01_medical_hip_morse_taper/](demos/01_medical_hip_morse_taper/) (`.inp`, `.k`, ASME V&V 40 certificate).

![Hip Morse Taper Step 1 — B-Rep Boundary Conditions](assets/screenshots/demo1_medical_taper_bc_pre.jpg)

![Hip Morse Taper Step 2 — Z-Axis Cross-Section & Conformal Audit](assets/screenshots/demo1_medical_taper_clipped.jpg)

---

### Benchmark 2 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

- **Upstream CAD provenance:** Multi-port flanged manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)), meshed to **14,945** quadratic `C3D10` nodes (**7,903** elements, h<sub>max</sub> = 1.2 mm with 0.4 mm local port refinement).
- **Loading & boundary conditions:** Bolted flanges clamped (`FLANGE_CLAMPED`), internal coolant pressure (`INNER_PRESSURE`, 15 MPa), shrink-fit interference (`SHRINK_CONTACT`, δ<sub>fit</sub> = 0.030 mm, μ = 0.15), forced liquid convection (`ROBIN_WALL`, `COOLING_SLEEVE`, h = 6,500 W/m²·K, T<sub>fluid</sub> = 355 K, T<sub>0</sub> = 293 K, t = 4.0 s) with Chaboche kinematic hardening.
- **Verified outputs:** R<sub>PDE,max</sub> = 0.0147 (< 0.05), peak transient wall temperature 354.3 K at t = 4.0 s (separate short-transient thermal validation against CalculiX 2.21 achieved 0.0% discrepancy at 297.9985 K; see [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md)), σ<sub>vm,max</sub> = 158.0 MPa, contact pressure p<sub>c</sub> = 40.1 MPa with axial thermal micro-slip s<sub>slip</sub> = 19.0 µm, 95% conformal lower sealing bound p<sub>c,95%</sub><sup>−</sup> = 40.33 ± 0.25 MPa (lower bound 40.08 MPa ≥ 35.0 MPa, **SEALED**).
- **Artifacts:** [demos/02_datacenter_liquid_manifold/](demos/02_datacenter_liquid_manifold/) (`.inp`, `.k`, ASME V&V 40 certificate).

![Direct-to-Chip Manifold Step 1 — 6 B-Rep Boundary Groups](assets/screenshots/demo2_datacenter_manifold_bc_pre.jpg)

![Direct-to-Chip Manifold Step 2 — X-Axis Thermal Cross-Section & Conformal Audit](assets/screenshots/demo2_datacenter_manifold_clipped.jpg)

---

## Independent Verification

Verify every SHA-256 digest and parse the exported `C3D10` node counts, element counts, and boundary sets using Python 3 standard library only:

```bash
python3 scripts/verify_benchmarks.py
```

Or check the manifest directly with `sha256sum`:

```bash
cd demos && sha256sum -c SHA256SUMS.txt
```

Run either exported finite element deck independently in CalculiX (`ccx`) or Abaqus:

```bash
cd demos/01_medical_hip_morse_taper && ccx medical_hip_stem_taper
cd demos/02_datacenter_liquid_manifold && ccx datacenter_liquid_manifold
```

Full cross-check metrics and workstation telemetry are documented in [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md).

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
    └── verify_benchmarks.py
```

This showcase repository contains public benchmark decks, V&V certificates, brand graphics, and read-only verification scripts only. No proprietary solver source code, compiled binaries, or model weights are distributed here.
