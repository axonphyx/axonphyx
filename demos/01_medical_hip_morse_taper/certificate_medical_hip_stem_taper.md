# Numerical Verification & OOD Audit Report — AXONPHYX (V5.0-C3D10)

> **Scope note:** Automated numerical equilibrium and out-of-domain (OOD) screening report. Numerical verification only — no experimental validation and not a formal ASME V&V 40 certification.

- **Timestamp (UTC):** `2026-11-28T14:39:07.237567+00:00`
- **Request ID:** `AXONPHYX_HIP_V03`
- **Verdict:** **VERIFICATION_REQUIRED**
- **Active stratum:** `Ti-6Al-4V__damage_fracture_nasgro` (`Ti-6Al-4V`)
- **Normalized weak PDE residual (`||r_weak||_2 / ||f_ext||_2`):** `R_PDE_max = 0.016533` (internal screening limit `0.05`; high-precision convergence target `<= 0.005`)
- **Disjoint calibration/test split SHA-256:** `dec503237f9f6750a0142ef851de406c19451655eb39a344312e2cea7d56863e`
- **Report JSON SHA-256:** `dc580d5a48ce3fe483e2651f91b7808ec094a904737506f56b30d4bb7daeccad`
- **Upstream CAD source (`.step`):** `medical_hip_stem_taper.step` (SHA-256: `e1af9605341cc204c9cba56d0f96553f7ddb56ce97a8b2334f3fc2e3bc81ca8e`)
- **Volumetric mesh:** `C3D10` — `12304` nodes, `7073` elements, h<sub>max</sub> = 1.0 mm

## Out-of-Domain / Verification-Required Diagnostics
- `V50_OOD_GEOM_FEATURE: g=1.067 outside [1.099, 1.337]`
- `V50_OOD_SPECTRAL_GEOMETRY: d_spec=177.020 > 3.0`

## Quantities of Interest & Conformal UQ Status
> **OOD Conformal Invalidation:** Because this geometry/loading is flagged out-of-domain (`VERIFICATION_REQUIRED`), exchangeability is violated and the direct 3D AMG physics solver path was executed. Surrogate 95% conformal intervals are explicitly **invalidated** (`N/A — OOD`).

| QoI | Computed Value | 95% Conformal Interval | Status |
| :--- | :---: | :---: | :---: |
| `D_max` | 0 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |
| `K_eq_mpa_sqrt_mm` | 156.051 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |
| `delta_K1_margin` | 1.55776 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |
| `peak_force_n` | 3469.67 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |

## Fracture & NASGRO Fatigue Evaluation (ΔK₁)
- Driving cyclic stress: σ<sub>cyc</sub> = `111.74 MPa` (source: `FE_NECK_MAX_PRINCIPAL_S1`)
- K<sub>eq</sub> = `4.9348 MPa√m` vs K<sub>Ic</sub> = `65.0 MPa√m`
- Applied range vs threshold: ΔK<sub>app</sub> = `4.4413 MPa√m` vs ΔK<sub>th</sub>(R) = `2.8511 MPa√m` (material R → 1 parameter ΔK<sub>1</sub> = `2.2 MPa√m`)
- Crack growth rate: da/dN = `8.527e-07 mm/cycle`
- Active propagation: `True` • Unstable fracture: `False`

## Analytical Taper Interference Estimate (Non-Contact Monolithic Mesh)
- Model: `ANALYTICAL_INTERFERENCE_ESTIMATE` (not a nonlinear 2-body contact solve)
- Nominal analytical contact pressure estimate: `187.3 MPa` (peak `259.91 MPa`), relative tangential displacement `66.67 µm`

## Applied Boundary Conditions (B-Rep)
- `STEM_FIXED` → `fixed`
- `TAPER_SLAVE` → `mortar`
- `TAPER_MASTER` → `mortar`
- `HEAD_LOAD` → `pressure`
- `FREE_SURFACE` → `free`
