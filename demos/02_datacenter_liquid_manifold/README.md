# Benchmark 02 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

## Geometry & Mesh Provenance
- **Upstream CAD source:** Multi-port flanged liquid manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)).
- **Source STEP SHA-256:** `20531e4ffb712abff7eeaf4289f58453952050dbf20317ddb5f7bc08b4c46074`
- **Volumetric mesh:** 14,945 quadratic tetrahedral `C3D10` nodes, 7,903 elements (h<sub>max</sub> = 1.2 mm global, 0.4 mm local port refinement, min det(J) = 4.511 × 10<sup>−2</sup> > 0), monolithic single-body mesh.

## Material & Boundary Conditions (Identical in AXONPHYX and `.inp`)
- **Alloy:** `316L` austenitic stainless steel (E = 193.0 GPa, ν = 0.30, ρ = 7.99 × 10<sup>−9</sup> t/mm³, k = 14.6 mW/(mm·K), c<sub>p</sub> = 5.0 × 10<sup>8</sup> mm²/(s²·K), α = 1.6 × 10<sup>−5</sup> /K).
- **Extracted B-Rep boundary groups:**
  - `FLANGE_CLAMPED` (852 faces): Fixed bolted flange faces and M10 bolt holes (u = 0).
  - `INNER_PRESSURE` (462 faces): Main internal bore and dome under 15 MPa coolant pressure (`*DSLOAD`).
  - `ROBIN_WALL` (458 faces) & `COOLING_SLEEVE` (335 faces): Forced liquid convection on both wetted Robin surfaces (h = 6,500 W/m²·K, T<sub>fluid</sub> = 355 K, T<sub>0</sub> = 293 K, t = 4.0 s, 5 implicit steps of 0.8 s; exact `T6` quadrature in AXONPHYX and `*FILM` in CalculiX).
  - `SHRINK_CONTACT` (424 faces): Cylindrical sleeve region used for post-processed analytical Lamé shrink-fit estimate.
  - `FREE_SURFACE` (1,927 faces): Traction-free ribs and outer walls.

## Verified Volumetric Outputs (Direct GPU AMG Solver vs. CalculiX 2.21, Coupled Thermoelastic `C3D10`)
- **Peak wall temperature (t = 4.0 s):** T<sub>max</sub> = `353.189 K` (AXONPHYX) vs. `354.410 K` (CalculiX 2.21, diff −1.221 K) — **`rel_L2(T − T₀) = 0.570%`**, `corr = 0.999979`
- **Displacement \|u\|<sub>max</sub>:** `0.05169 mm` (AXONPHYX) vs. `0.05089 mm` (CalculiX 2.21) — **`rel_L2(u) = 1.690%`**, `corr = 0.999972`
- **Interior Von Mises stress (excl. clamped BCs):** p99 = `95.55 MPa` (AXONPHYX) vs. `95.52 MPa` (CalculiX 2.21) — **`rel_L2(σ_vm) = 0.669%`**, `corr = 0.999905` (global peak `133.6 MPa`)
- **Normalized weak PDE residual (`||r_weak||₂ / ||f_ext||₂`):** R<sub>PDE,max</sub> = `0.000497` (`6.85 s` warm GPU vs. `63.97 s` `ccx SPOOLES OMP=4` / `105.92 s` `SPOOLES OMP=1`; PaStiX/PARDISO not linked in distro `ccx 2.21` — see [../AUDIT_BENCHMARKS.md](../AUDIT_BENCHMARKS.md))

## Post-Processed Analytical Shrink-Fit Estimate (Not Validated by Monolithic `ccx` Deck)
- **Analytical Lamé shrink-fit estimate (`SHRINK_CONTACT`, δ<sub>fit</sub> = 0.030 mm):** `p_c = k_n · (δ_fit + u_r) = 1,442.54 × (0.030 + 0.00854) = 55.6 MPa` nominal (cold baseline `43.28 MPa`; `v0.1.0` uncoupled value was `40.1 MPa` due to `u_r = −0.00220 mm` before thermal expansion was coupled — see [../../CHANGELOG.md](../../CHANGELOG.md)). **Analytical estimate only**, not a nonlinear 2-body contact solve (see [../03_verification_suite/](../03_verification_suite/) Case 04 for 2-body Dual-Mortar contact verification).
- **OOD & Conformal UQ verdict:** `VERIFICATION_REQUIRED` (`d_spec = 165.566 > 3.0`) — exchangeability violated, all 95% surrogate conformal bounds and conformal sealing guarantees are explicitly **invalidated** (`conformal_guarantee_valid = False`, `ANALYTICAL_ESTIMATE_UNVERIFIED_OOD`).

## Included Files & Independent Cross-Check
- `datacenter_liquid_manifold.inp` — CalculiX 2.21 / Abaqus `C3D10` deck (`*COUPLED TEMPERATURE-DISPLACEMENT`, `*DSLOAD`, `*FILM`, `*EXPANSION`).
- `datacenter_liquid_manifold.k` — LS-DYNA keyword deck (`*MAT_224`, `*MAT_THERMAL_ISOTROPIC`, `*ELEMENT_SOLID`).
- `certificate_datacenter_liquid_manifold.md` — Timestamped numerical verification & OOD audit report.

```bash
ccx datacenter_liquid_manifold
# Or automated parity gate from repo root:
python3 scripts/crosscheck_ccx.py
```
