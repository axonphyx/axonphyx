# Benchmark 01 — Orthopedic Hip Stem Morse Taper (Ti-6Al-4V)

## Geometry & Mesh Provenance
- **Upstream CAD source:** Modular orthopedic hip stem assembly, University of Navarra ([Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723), CC-BY-4.0).
- **Source STEP SHA-256:** `e1af9605341cc204c9cba56d0f96553f7ddb56ce97a8b2334f3fc2e3bc81ca8e`
- **Volumetric mesh:** 12,304 quadratic tetrahedral `C3D10` nodes, 7,073 elements (h<sub>max</sub> = 1.0 mm at the taper contact zone, min det(J) = 5.405 × 10<sup>−5</sup> > 0).

## Material & Boundary Conditions
- **Alloy:** `Ti-6Al-4V` (E = 113.8 GPa, ν = 0.342, σ<sub>y0</sub> = 880 MPa, K<sub>Ic</sub> = 65.0 MPa√m, ΔK<sub>1</sub> = 2.2 MPa√m).
- **Extracted B-Rep boundary groups:**
  - `STEM_FIXED` (202 tris): Fixed displacement (u = 0) at the distal femoral stem.
  - `TAPER_SLAVE` (177 tris) / `TAPER_MASTER` (157 tris): Conical frictional contact (δ<sub>fit</sub> = 0.025 mm, μ = 0.20).
  - `HEAD_LOAD` (550 tris): Physiological severe gait / stair-climbing load (P<sub>head</sub> = 45 MPa, resultant joint force 3.47 kN ≈ 4.5× BW).
  - `FREE_SURFACE` (1,996 tris): Traction-free exterior (σ · n = 0).
- **Postulated surface flaw (NASGRO):** depth a = 0.8 mm, half-length c = 1.5 mm, cyclic stress σ<sub>cyc</sub> = 260 MPa, load ratio R = 0.10.

## Verified Outputs
- **Normalized weak PDE residual:** R<sub>PDE,max</sub> = 0.0112 (internal residual limit ≤ 0.05)
- **Peak Von Mises stress:** σ<sub>vm,max</sub> = 148.6 MPa
- **Conical contact pressure & micro-slip:** p<sub>c</sub> = 181.3 MPa (peak 234.9 MPa), tangential Mortar micro-slip s<sub>slip</sub> = 49.7 µm
- **Ductile damage:** D<sub>max</sub> = 0.0000 (95% physically clamped conformal interval [0.0000, 0.0048], normalized half-width 4.80%)
- **Fracture toughness ratio:** K<sub>I</sub> / K<sub>Ic</sub> = 11.5 / 65.0 MPa√m
- **Applied fatigue range vs. threshold:** ΔK<sub>app</sub> / ΔK<sub>th</sub>(R) = 10.33 / 2.85 MPa√m (material R → 1 parameter ΔK<sub>1</sub> = 2.20 MPa√m)
- **Credibility & UQ audit verdict (ASME V&V 40):** `VERIFICATION_REQUIRED` (explicit out-of-domain spectral geometry guard triggered instead of silent extrapolation).

## Included Files
- `medical_hip_stem_taper.inp` — CalculiX / Abaqus `C3D10` deck with B-Rep node sets and material cards.
- `medical_hip_stem_taper.k` — LS-DYNA keyword deck (`*MAT_224`, `*ELEMENT_SOLID`).
- `certificate_medical_hip_stem_taper.md` — Timestamped ASME V&V 40 Credibility & UQ audit report.

## Independent Cross-Check
```bash
ccx medical_hip_stem_taper
```
