# Benchmark 01 — Orthopedic Hip Stem (Ti-6Al-4V, ISO 7206-4)

## Geometry & Mesh Provenance
- **Upstream CAD source:** Modular orthopedic hip stem assembly, University of Navarra ([Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723), CC-BY-4.0).
- **Source STEP SHA-256:** `e1af9605341cc204c9cba56d0f96553f7ddb56ce97a8b2334f3fc2e3bc81ca8e`
- **Volumetric mesh:** 12,304 quadratic tetrahedral `C3D10` nodes, 7,073 elements (h<sub>max</sub> = 1.0 mm, min det(J) = 5.405 × 10<sup>−5</sup> > 0), monolithic single-body mesh.

## Material & Boundary Conditions (Identical in AXONPHYX and `.inp`)
- **Alloy:** `Ti-6Al-4V` (E = 113.8 GPa, ν = 0.342, σ<sub>y0</sub> = 880 MPa, Voce `*PLASTIC` table exported, K<sub>Ic</sub> = 65.0 MPa√m, ΔK<sub>1</sub> = 2.2 MPa√m). Because global peak stress (`198.8 MPa`) remains well below `880 MPa`, this case operates in the **elastic regime** (`D_max = 0`). Active J2 Voce elastoplasticity (`PEEQ_max = 0.00773`) is verified separately against CalculiX `*PLASTIC` in [../03_verification_suite/](../03_verification_suite/).
- **Fixed boundary:** `STEM_POTTED_ISO` (1,356 nodes, x ≤ −95.0 mm per ISO 7206-4 distal potting, u = 0).
- **Loading:** Physiological severe gait / stair-climbing resultant load of `3,469.7 N` (~4.5× BW) along `[−0.76, −0.65, 0]`, distributed on `HEAD_LOAD` via identical `*CLOAD` nodal forces in both AXONPHYX and CalculiX.
- **Additional B-Rep groups:** `STEM_FIXED` (202 faces), `TAPER_SLAVE` (177 internal faces), `TAPER_MASTER` (157 internal faces), `HEAD_LOAD` (550 faces), `FREE_SURFACE` (1,996 faces).

## Verified Volumetric Outputs (Direct GPU AMG Solver vs. CalculiX 2.21)
- **Displacement \|u\|<sub>max</sub>:** `0.87950 mm` (AXONPHYX) vs. `0.87949 mm` (CalculiX 2.21) — **`rel_L2(u) = 0.018%`**, `corr = 1.000000`
- **Interior Von Mises stress (excl. potting BCs):** p99 = `122.08 MPa` (AXONPHYX) vs. `122.08 MPa` (CalculiX 2.21) — **`rel_L2(σ_vm) = 0.077%`**, `corr = 1.000000` (global peak `198.8 MPa` at potting edge)
- **Normalized weak PDE residual (`||r_weak||₂ / ||f_ext||₂`):** R<sub>PDE,max</sub> = `0.0165` (internal screening limit ≤ 0.05; reference `L2` error vs. `ccx` is `0.018%`)
- **Ductile damage:** D<sub>max</sub> = `0.0000` (elastic regime, σ ≪ σ<sub>y0</sub> = 880 MPa)

## Post-Processed Mode-I Fracture & Analytical Fit Estimates (Not Validated by Monolithic `ccx` Deck)
- **NASGRO Mode-I fatigue evaluation (FE maximum principal tensile stress σ<sub>1</sub> at femoral neck x ≥ −70 mm, excl. load patch: σ<sub>cyc</sub> = `111.74 MPa`, element-averaged nodal projection; `ccx` surface extrapolation `132.44 MPa`; a = 0.8 mm, c = 1.5 mm, R = 0.10):**
  - K<sub>I</sub> / K<sub>Ic</sub> = `4.93 / 65.0 MPa√m`
  - ΔK<sub>app</sub> / ΔK<sub>th</sub>(R) = `4.44 / 2.85 MPa√m` (material ΔK<sub>1</sub> = 2.20 MPa√m)
  - Crack growth rate: da/dN = `8.527 × 10⁻⁷ mm/cycle` (`propagating = True`, `unstable_fracture = False`)
- **Analytical taper interference pressure estimate:** `187.3 MPa` nominal (δ<sub>fit</sub> = 0.025 mm, μ = 0.20) — analytical estimate only, **not** a nonlinear 2-body contact solve (see [../03_verification_suite/](../03_verification_suite/) Case 04 for 2-body Dual-Mortar contact verification).
- **OOD & Conformal UQ verdict:** `VERIFICATION_REQUIRED` (`d_spec = 177.020 > 3.0`) — exchangeability violated, all 95% surrogate conformal intervals explicitly **invalidated** (`INVALIDATED_OOD_NO_GUARANTEE`).

## Included Files & Independent Cross-Check
- `medical_hip_stem_taper.inp` — CalculiX 2.21 / Abaqus `C3D10` deck (`*PLASTIC`, `*BOUNDARY`, `*CLOAD`).
- `medical_hip_stem_taper.k` — LS-DYNA keyword deck (`*MAT_224`, `*ELEMENT_SOLID`).
- `certificate_medical_hip_stem_taper.md` — Timestamped numerical verification & OOD audit report.

```bash
ccx medical_hip_stem_taper
# Or automated parity gate from repo root:
python3 scripts/crosscheck_ccx.py
```
