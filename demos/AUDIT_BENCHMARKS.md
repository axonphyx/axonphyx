# AXONPHYX Public Benchmark V&V Audit Summary

All volumetric `C3D10` meshes, field outputs, weak PDE residuals ($R_{\text{PDE}}$), conformal intervals ($\hat{y} \pm q_{95\%}$), and CalculiX 2.21 cross-checks recorded below originate from live execution on an air-gapped workstation equipped with an 8 GB NVIDIA Quadro M4000 GPU. No synthetic overrides or forced certification flags were used.

## Benchmark Summary Table

| Metric | Benchmark 01 — Hip Morse Taper (`Ti-6Al-4V`) | Benchmark 02 — Direct-to-Chip Manifold (`316L`) |
| :--- | :---: | :---: |
| Element type | Quadratic `C3D10` | Quadratic `C3D10` |
| Mesh size (nodes / elements) | 12,304 / 7,073 | 14,945 / 7,903 |
| Target mesh size $h_{\max}$ | $1.0\text{ mm}$ | $1.2\text{ mm}$ ($0.4\text{ mm}$ ports) |
| Minimum Jacobian $\det(J)$ | $5.405 \times 10^{-5} > 0$ | $4.511 \times 10^{-2} > 0$ |
| Weak PDE residual $R_{\text{PDE,max}}$ | `0.0112` (limit $\le 0.05$) | `0.0147` (limit $\le 0.05$) |
| Peak Von Mises stress $\sigma_{\text{vm,max}}$ | `148.6 MPa` ($3.47\text{ kN}$ gait load) | `158.0 MPa` |
| Contact pressure $p_c$ / micro-slip $s_{\text{slip}}$ | `181.3 MPa` / `49.7 µm` | `40.1 MPa` / `19.0 µm` |
| Peak temperature $T_{\max}$ | — (isothermal mechanical) | `354.3 K` ($t = 4.0\text{ s}$) |
| Fracture / sealing criterion | $K_I / K_{\text{Ic}} = 11.5 / 65.0$, $\Delta K_{\text{app}} / \Delta K_{\text{th}} = 10.33 / 2.85\text{ MPa}\sqrt{\text{m}}$ | $p_{c,95\%}^- = 40.08\text{ MPa} \ge 35.0\text{ MPa}$ (**SEALED**) |
| Credibility & UQ verdict (ASME V&V 40) | `VERIFICATION_REQUIRED` (OOD geometry guard) | `VERIFICATION_REQUIRED` (OOD load/geometry guard) |

## Out-of-Domain Safety Behavior & Closed-Loop Active Learning

Both benchmark assemblies use complex multi-surface B-Rep CAD geometries outside the calibration envelope of standard cylindrical strata. Rather than extrapolating silently, the ASME V&V 40 conformal monitor flags both runs as `VERIFICATION_REQUIRED` with explicit geometric and load diagnostics while still satisfying weak equilibrium ($R_{\text{PDE,max}} < 0.02$). Out-of-domain cases can trigger an automated CalculiX / `code_aster` reference solve followed by continuous low-rank (LoRA) adapter updates. Samples used for LoRA fine-tuning are strictly excluded from the held-out conformal calibration split (`n = 50`) to preserve exchangeability.

## Measured Execution Times (Quadro M4000 8 GB, `C3D10`)

- **Benchmark 01 (Hip Morse Taper, `12,304` nodes / `7,073` `C3D10`):**
  - STEP import + `C3D10` meshing + B-Rep & Gauss operators: `2.39 s` cold (`0.03 s` cached)
  - Full 3-step coupled damage solve: `13.38 s` cold (incl. JIT compile), `7.06 – 9.23 s` warm (`8.78 s` in official screenshot capture) → `~9.5 – 11.7 s` end-to-end (cold mesh + warm solve)
  - Independent CalculiX 2.21 execution (`ccx medical_hip_stem_taper`, `OMP_NUM_THREADS=4`): `2.55 s` (`EXIT = 0`, `0` errors, `0` warnings)
- **Benchmark 02 (Direct-to-Chip Manifold, `14,945` nodes / `7,903` `C3D10`):**
  - Full 5-step transient thermal + mechanical solve: `31.92 s` cold (`27.19 s` in official screenshot capture)
  - Independent CalculiX 2.21 execution (`ccx datacenter_liquid_manifold`, `OMP_NUM_THREADS=4`, 5-step `*COUPLED TEMPERATURE-DISPLACEMENT`): `47.77 s` (`EXIT = 0`, `0` errors, `0` warnings)

## Independent Reference Solver Cross-Check

- **Short-transient thermal reference validation (`316L`, CalculiX 2.21):** On a dedicated short-transient thermal validation case (distinct from the full $t = 4.0\text{ s}$, $T_{\text{fluid}} = 355\text{ K}$ demonstrator run that reaches $354.3\text{ K}$), peak wall temperature matched CalculiX 2.21 with `0.0%` relative discrepancy (`297.9985 K` vs. `297.9985 K`, weak equilibrium residual $R_{\text{PDE,max}} = 0.0145$).
- **Exported FEA decks:** Both benchmarks include CalculiX 2.21-verified `.inp` (`C3D10` standard node order, `*SURFACE`, `*DSLOAD`, `*FILM`, `*COUPLED TEMPERATURE-DISPLACEMENT`) and LS-DYNA `.k` decks verified against `demos/SHA256SUMS.txt` via `python3 scripts/verify_benchmarks.py`.

## Workstation Hardware Footprint

- **GPU:** NVIDIA Quadro M4000 (8,192 MiB VRAM)
- **Peak cumulative VRAM during live C3D10 solves:** `< 1.4 GiB` (`1,370 MiB` after Benchmark 01, `1,343 MiB` after Benchmark 02)
- **WebGL1 3D viewport footprint:** `12.5–12.8 MiB` VRAM with automatic `WEBGL_lose_context` release during GPU compute
- **Browser audit (`1920x1080` Chromium):** `0` application console errors, `0` uncaught page errors, strict CSP (`style-src 'self'`, `script-src 'self'`, `img-src 'self' data:`)
