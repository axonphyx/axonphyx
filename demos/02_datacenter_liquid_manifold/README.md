# Benchmark 02 — Data Center Direct-to-Chip Liquid Cooling Manifold (316L)

## Geometry & Mesh Provenance
- **Upstream CAD source:** Multi-port flanged liquid manifold ([Parsahm86/Multi-port-Flanged-Manifold-solidworks](https://github.com/Parsahm86/Multi-port-Flanged-Manifold-solidworks)).
- **Source STEP SHA-256:** `20531e4ffb712abff7eeaf4289f58453952050dbf20317ddb5f7bc08b4c46074`
- **Volumetric mesh:** 14,945 quadratic tetrahedral `C3D10` nodes, 7,903 elements ($h_{\max} = 1.2\text{ mm}$ global, $0.4\text{ mm}$ local port refinement, $\min \det(J) = 4.511 \times 10^{-2} > 0$).

## Material & Boundary Conditions
- **Alloy:** `316L` austenitic stainless steel ($E = 193.0\text{ GPa}$, $\nu = 0.30$, $\sigma_{y0} = 290\text{ MPa}$, $\lambda = 14.6\text{ W/m}\cdot\text{K}$, Chaboche cyclic kinematic hardening).
- **Extracted B-Rep boundary groups:**
  - `FLANGE_CLAMPED` (852 tris): Fixed bolted flange faces and M10 bolt holes ($u = 0$).
  - `INNER_PRESSURE` (462 tris): Main internal bore and dome under $15\text{ MPa}$ coolant pressure.
  - `ROBIN_WALL` (458 tris) & `COOLING_SLEEVE` (317 tris): Forced liquid convection ($h = 6,500\text{ W/m}^2\text{K}$, $T_{\text{fluid}} = 355\text{ K}$, $T_0 = 293\text{ K}$, $t = 4.0\text{ s}$).
  - `SHRINK_CONTACT` (424 tris): Cylindrical shrink-fit sleeve ($\delta_{\text{fit}} = 0.030\text{ mm}$, $\mu = 0.15$).
  - `FREE_SURFACE` (1,915 tris): Traction-free ribs and outer walls ($\sigma \cdot n = 0$).

## Verified Outputs
- **Normalized weak PDE residual:** $R_{\text{PDE,max}} = 0.0147$ (internal residual limit $\le 0.05$)
- **Peak wall temperature ($t = 4.0\text{ s}$):** $T_{\max} = 354.3\text{ K}$ ($0.0\%$ thermal discrepancy vs. CalculiX 2.21 reference check)
- **Peak Von Mises stress:** $\sigma_{\text{vm,max}} = 158.0\text{ MPa}$
- **Contact pressure & thermal micro-slip:** $p_c = 40.1\text{ MPa}$, axial Mortar micro-slip $s_{\text{slip}} = 19.0\;\mu\text{m}$
- **95% conformal sealing guarantee:** $p_{c,95\%}^- = 40.33 \pm 0.25\text{ MPa}$ (lower bound $40.08\text{ MPa} \ge 35.0\text{ MPa}$ requirement — **SEALED**)
- **Credibility & UQ audit verdict (ASME V&V 40):** `VERIFICATION_REQUIRED` (explicit out-of-domain load/spectral geometry guard triggered).

## Included Files
- `datacenter_liquid_manifold.inp` — CalculiX / Abaqus `C3D10` deck with B-Rep node sets and thermal/mechanical cards.
- `datacenter_liquid_manifold.k` — LS-DYNA keyword deck (`*MAT_224`, `*MAT_THERMAL_ISOTROPIC`, `*ELEMENT_SOLID`).
- `certificate_datacenter_liquid_manifold.md` — Timestamped ASME V&V 40 Credibility & UQ audit report.

## Independent Cross-Check
```bash
ccx datacenter_liquid_manifold
```
