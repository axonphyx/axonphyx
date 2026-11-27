# Benchmark 01 — Orthopedic Hip Stem Morse Taper (Ti-6Al-4V)

## Geometry & Mesh Provenance
- **Upstream CAD source:** Modular orthopedic hip stem assembly, University of Navarra ([Zenodo DOI 10.5281/zenodo.19084723](https://doi.org/10.5281/zenodo.19084723), CC-BY-4.0).
- **Source STEP SHA-256:** `e1af9605341cc204c9cba56d0f96553f7ddb56ce97a8b2334f3fc2e3bc81ca8e`
- **Volumetric mesh:** 12,304 quadratic tetrahedral `C3D10` nodes, 7,073 elements ($h_{\max} = 1.0\text{ mm}$ at the taper contact zone, $\min \det(J) = 5.405 \times 10^{-5} > 0$).

## Material & Boundary Conditions
- **Alloy:** `Ti-6Al-4V` ($E = 113.8\text{ GPa}$, $\nu = 0.342$, $\sigma_{y0} = 880\text{ MPa}$, $K_{\text{Ic}} = 65.0\text{ MPa}\sqrt{\text{m}}$, $\Delta K_1 = 2.2\text{ MPa}\sqrt{\text{m}}$).
- **Extracted B-Rep boundary groups:**
  - `STEM_FIXED` (202 tris): Fixed displacement ($u = 0$) at the distal femoral stem.
  - `TAPER_SLAVE` (177 tris) / `TAPER_MASTER` (157 tris): Conical frictional contact ($\delta_{\text{fit}} = 0.025\text{ mm}$, $\mu = 0.20$).
  - `HEAD_LOAD` (550 tris): Physiological severe gait / stair-climbing load ($P_{\text{head}} = 45\text{ MPa}$, resultant joint force $3.47\text{ kN} \approx 4.5\times\text{BW}$).
  - `FREE_SURFACE` (1,996 tris): Traction-free exterior ($\sigma \cdot n = 0$).
- **Postulated surface flaw (NASGRO):** depth $a = 0.8\text{ mm}$, half-length $c = 1.5\text{ mm}$, cyclic stress $\sigma_{\text{cyc}} = 260\text{ MPa}$, load ratio $R = 0.10$.

## Verified Outputs
- **Normalized weak PDE residual:** $R_{\text{PDE,max}} = 0.0112$ (internal residual limit $\le 0.05$)
- **Peak Von Mises stress:** $\sigma_{\text{vm,max}} = 148.6\text{ MPa}$
- **Conical contact pressure & micro-slip:** $p_c = 181.3\text{ MPa}$ (peak $234.9\text{ MPa}$), tangential Mortar micro-slip $s_{\text{slip}} = 49.7\;\mu\text{m}$
- **Ductile damage:** $D_{\max} = 0.0000$ (95% physically clamped conformal interval $[0.0000, 0.0048]$, normalized half-width $4.80\%$)
- **Fracture toughness ratio:** $K_I / K_{\text{Ic}} = 11.5 / 65.0\text{ MPa}\sqrt{\text{m}}$
- **Applied fatigue range vs. threshold:** $\Delta K_{\text{app}} / \Delta K_{\text{th}}(R) = 10.33 / 2.85\text{ MPa}\sqrt{\text{m}}$ (material $R \to 1$ parameter $\Delta K_1 = 2.20\text{ MPa}\sqrt{\text{m}}$)
- **Credibility & UQ audit verdict (ASME V&V 40):** `VERIFICATION_REQUIRED` (explicit out-of-domain spectral geometry guard triggered instead of silent extrapolation).

## Included Files
- `medical_hip_stem_taper.inp` — CalculiX / Abaqus `C3D10` deck with B-Rep node sets and material cards.
- `medical_hip_stem_taper.k` — LS-DYNA keyword deck (`*MAT_224`, `*ELEMENT_SOLID`).
- `certificate_medical_hip_stem_taper.md` — Timestamped ASME V&V 40 Credibility & UQ audit report.

## Independent Cross-Check
```bash
ccx medical_hip_stem_taper
```
