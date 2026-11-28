# Numerical Verification & OOD Audit Report — AXONPHYX (V5.0-C3D10)

> **Scope note:** Automated numerical equilibrium and out-of-domain (OOD) screening report. Numerical verification only — no experimental validation and not a formal ASME V&V 40 certification.

- **Timestamp (UTC):** `2026-11-28T10:22:24.823662+00:00`
- **Request ID:** `STUDIO_MX09H0TD`
- **Verdict:** **VERIFICATION_REQUIRED**
- **Active stratum:** `316L__standard_elastic_thermal` (`316L`)
- **Normalized weak PDE residual (`||r_weak||_2 / ||f_ext||_2`):** `R_PDE_max = 0.000497` (internal screening limit `0.05`; high-precision convergence target `<= 0.005`)
- **Disjoint calibration/test split SHA-256:** `dec503237f9f6750a0142ef851de406c19451655eb39a344312e2cea7d56863e`
- **Report JSON SHA-256:** `e6bd73f256aa3be85bf4d4e62ddb73059bff4fa58ba28b12adae1e565f72c1e7`
- **Upstream CAD source (`.step`):** `datacenter_liquid_manifold.step` (SHA-256: `20531e4ffb712abff7eeaf4289f58453952050dbf20317ddb5f7bc08b4c46074`)
- **Volumetric mesh:** `C3D10` — `14945` nodes, `7903` elements, h<sub>max</sub> = 1.2 mm

## Out-of-Domain / Verification-Required Diagnostics
- `V50_OOD_LOAD_FEATURE: load=0.052 outside [0.080, 0.222]`
- `V50_OOD_SPECTRAL_GEOMETRY: d_spec=165.566 > 3.0`

## Quantities of Interest & Conformal UQ Status
> **OOD Conformal Invalidation:** Because this geometry/loading is flagged out-of-domain (`VERIFICATION_REQUIRED`), exchangeability is violated and the direct 3D AMG physics solver path was executed. Surrogate 95% conformal intervals are explicitly **invalidated** (`N/A — OOD`).

| QoI | Computed Value | 95% Conformal Interval | Status |
| :--- | :---: | :---: | :---: |
| `sigma_vm_max_mpa` | 133.596 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |
| `u_max_mm` | 0.0516853 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |
| `T_wall_max_k` | 353.189 | N/A (OOD — invalidated) | INVALIDATED_OOD (no 95% guarantee) |

## Analytical Shrink-Fit Sealing Estimate (Non-Contact Monolithic Mesh)
- Model: `ANALYTICAL_LAME_INTERFERENCE_ESTIMATE` (not a nonlinear 2-body contact solve)
- Nominal analytical contact pressure estimate: `55.584 MPa` (user target: `35.0 MPa`)
- Conformal 95% guarantee valid: `False` • Status: `ANALYTICAL_ESTIMATE_UNVERIFIED_OOD`

## Applied Boundary Conditions (B-Rep)
- `FLANGE_CLAMPED` → `fixed`
- `INNER_PRESSURE` → `pressure`
- `ROBIN_WALL` → `robin`
- `COOLING_SLEEVE` → `robin`
- `SHRINK_CONTACT` → `mortar`
- `FREE_SURFACE` → `free`
