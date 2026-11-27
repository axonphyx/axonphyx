# Benchmark 02 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

## Geometry & Mesh Provenance
- **Upstream CAD source:** Multi-port flanged liquid manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)).
- **Source STEP SHA-256:** `20531e4ffb712abff7eeaf4289f58453952050dbf20317ddb5f7bc08b4c46074`
- **Volumetric mesh:** 14,945 quadratic tetrahedral `C3D10` nodes, 7,903 elements (h<sub>max</sub> = 1.2 mm global, 0.4 mm local port refinement, min det(J) = 4.511 × 10<sup>−2</sup> > 0).

## Material & Boundary Conditions
- **Alloy:** `316L` austenitic stainless steel (E = 193.0 GPa, ν = 0.30, σ<sub>y0</sub> = 290 MPa, λ = 14.6 W/m·K, Chaboche cyclic kinematic hardening).
- **Extracted B-Rep boundary groups:**
  - `FLANGE_CLAMPED` (852 tris): Fixed bolted flange faces and M10 bolt holes (u = 0).
  - `INNER_PRESSURE` (462 tris): Main internal bore and dome under 15 MPa coolant pressure.
  - `ROBIN_WALL` (458 tris) & `COOLING_SLEEVE` (317 tris): Forced liquid convection (h = 6,500 W/m²·K, T<sub>fluid</sub> = 355 K, T<sub>0</sub> = 293 K, t = 4.0 s).
  - `SHRINK_CONTACT` (424 tris): Cylindrical shrink-fit sleeve (δ<sub>fit</sub> = 0.030 mm, μ = 0.15).
  - `FREE_SURFACE` (1,915 tris): Traction-free ribs and outer walls (σ · n = 0).

## Verified Outputs
- **Normalized weak PDE residual:** R<sub>PDE,max</sub> = 0.0147 (internal residual limit ≤ 0.05)
- **Peak wall temperature (t = 4.0 s):** T<sub>max</sub> = 354.3 K (separate short-transient thermal validation against CalculiX 2.21 achieved 0.0% discrepancy at 297.9985 K; see [../AUDIT_BENCHMARKS.md](../AUDIT_BENCHMARKS.md))
- **Peak Von Mises stress:** σ<sub>vm,max</sub> = 158.0 MPa
- **Contact pressure & thermal micro-slip:** p<sub>c</sub> = 40.1 MPa, axial Mortar micro-slip s<sub>slip</sub> = 19.0 µm
- **95% conformal sealing guarantee:** p<sub>c,95%</sub><sup>−</sup> = 40.33 ± 0.25 MPa (lower bound 40.08 MPa ≥ 35.0 MPa requirement — **SEALED**)
- **Credibility & UQ audit verdict (ASME V&V 40):** `VERIFICATION_REQUIRED` (explicit out-of-domain load/spectral geometry guard triggered).

## Included Files
- `datacenter_liquid_manifold.inp` — CalculiX / Abaqus `C3D10` deck with B-Rep node sets and thermal/mechanical cards.
- `datacenter_liquid_manifold.k` — LS-DYNA keyword deck (`*MAT_224`, `*MAT_THERMAL_ISOTROPIC`, `*ELEMENT_SOLID`).
- `certificate_datacenter_liquid_manifold.md` — Timestamped ASME V&V 40 Credibility & UQ audit report.

## Independent Cross-Check
```bash
ccx datacenter_liquid_manifold
```
