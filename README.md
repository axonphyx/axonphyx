![AXONPHYX Banner](assets/axonphyx-banner.png)

# AXONPHYX

**High-speed 3D nonlinear thermomechanical solver with physics-residual verification and ASME V&V 40 conformal uncertainty bounds.**

This repository publishes the official AXONPHYX brand assets, live cockpit benchmark captures, and SHA-256 verified finite element decks (`.inp`, `.k`) and V&V audit certificates for two industrial 3D `C3D10` benchmark assemblies. Every mesh, field value, residual, and conformal interval reported here comes from live solver execution without synthetic overrides.

---

## Core Capabilities

- **3D Nonlinear Mechanics:** Elastoplasticity (isotropic Voce and Chaboche kinematic hardening with Bauschinger effect), large-sliding frictional contact ($\delta_{\text{fit}}, \mu$, micro-slip $s_{\text{slip}}$), transient heat conduction with Robin convective boundaries ($h, T_{\text{wall}}$), ductile damage ($D \in [0, 0.995]$), and NASGRO fracture criteria ($K_I / K_{\text{Ic}}$, applied $\Delta K_{\text{app}}$ vs. $\Delta K_{\text{th}}(R)$).
- **Credibility & UQ Guardrails (ASME V&V 40):** Every solve enforces an internal weak equilibrium residual limit ($R_{\text{PDE}} \le 0.05$) and outputs physically clamped 95% conformal prediction intervals ($\hat{y} \pm q_{95\%}$, evaluated on a held-out split `n = 50`). Out-of-domain geometries trigger an explicit `VERIFICATION_REQUIRED` flag instead of silent extrapolation.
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

- **Upstream CAD provenance:** [Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723) (CC-BY-4.0, University of Navarra), meshed to **12,304** quadratic `C3D10` nodes (**7,073** elements, $h_{\max} = 1.0\text{ mm}$ at the taper interface).
- **Loading & boundary conditions:** Distal stem fixed (`STEM_FIXED`), conical frictional contact (`TAPER_SLAVE` / `TAPER_MASTER`, $\delta_{\text{fit}} = 0.025\text{ mm}$, $\mu = 0.20$), physiological severe gait / stair-climbing head load (`HEAD_LOAD`, $45\text{ MPa}$ / $3.47\text{ kN}$ resultant, $\sim 4.5\times\text{BW}$), postulated surface flaw ($a = 0.8\text{ mm}$, $c = 1.5\text{ mm}$, $\sigma_{\text{cyc}} = 260\text{ MPa}$, $R = 0.10$).
- **Verified outputs:** $R_{\text{PDE,max}} = 0.0112$ ($< 0.05$), $\sigma_{\text{vm,max}} = 148.6\text{ MPa}$, conical contact pressure $p_c = 181.3\text{ MPa}$ with tangential micro-slip $s_{\text{slip}} = 49.7\;\mu\text{m}$, ductile damage $D_{\max} = 0.0000$ (95% clamped interval $[0.0000, 0.0048]$, normalized half-width $4.80\%$), $K_I / K_{\text{Ic}} = 11.5 / 65.0\text{ MPa}\sqrt{\text{m}}$, $\Delta K_{\text{app}} / \Delta K_{\text{th}} = 10.33 / 2.85\text{ MPa}\sqrt{\text{m}}$, verdict `VERIFICATION_REQUIRED` (out-of-domain geometry guard active).
- **Artifacts:** [demos/01_medical_hip_morse_taper/](demos/01_medical_hip_morse_taper/) (`.inp`, `.k`, ASME V&V 40 certificate).

![Hip Morse Taper Step 1 — B-Rep Boundary Conditions](assets/screenshots/demo1_medical_taper_bc_pre.jpg)

![Hip Morse Taper Step 2 — Z-Axis Cross-Section & Conformal Audit](assets/screenshots/demo1_medical_taper_clipped.jpg)

---

### Benchmark 2 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

- **Upstream CAD provenance:** Multi-port flanged manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)), meshed to **14,945** quadratic `C3D10` nodes (**7,903** elements, $h_{\max} = 1.2\text{ mm}$ with $0.4\text{ mm}$ local port refinement).
- **Loading & boundary conditions:** Bolted flanges clamped (`FLANGE_CLAMPED`), internal coolant pressure (`INNER_PRESSURE`, $15\text{ MPa}$), shrink-fit interference (`SHRINK_CONTACT`, $\delta_{\text{fit}} = 0.030\text{ mm}$, $\mu = 0.15$), forced liquid convection (`ROBIN_WALL`, `COOLING_SLEEVE`, $h = 6,500\text{ W/m}^2\text{K}$, $T_{\text{fluid}} = 355\text{ K}$, $T_0 = 293\text{ K}$, $t = 4.0\text{ s}$) with Chaboche kinematic hardening.
- **Verified outputs:** $R_{\text{PDE,max}} = 0.0147$ ($< 0.05$), peak transient wall temperature $354.3\text{ K}$ at $t = 4.0\text{ s}$ (separate short-transient thermal validation against CalculiX 2.21 achieved $0.0\%$ discrepancy at $297.9985\text{ K}$; see [demos/AUDIT_BENCHMARKS.md](demos/AUDIT_BENCHMARKS.md)), $\sigma_{\text{vm,max}} = 158.0\text{ MPa}$, contact pressure $p_c = 40.1\text{ MPa}$ with axial thermal micro-slip $s_{\text{slip}} = 19.0\;\mu\text{m}$, 95% conformal lower sealing bound $p_{c,95\%}^- = 40.33 \pm 0.25\text{ MPa}$ (lower bound $40.08\text{ MPa} \ge 35.0\text{ MPa}$, **SEALED**).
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
