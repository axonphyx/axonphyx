# ASME V&V 40 Credibility & UQ Audit Report — AXONPHYX 5.0.0 (V5.0-C3D10)

- **Timestamp (UTC):** `2026-11-27T16:02:20.541926+00:00`
- **Request ID:** `STUDIO_MWZ669SK`
- **Verdict:** **VERIFICATION_REQUIRED**
- **Active stratum:** `Ti-6Al-4V__damage_fracture_nasgro` (`Ti-6Al-4V`)
- **Normalized weak PDE residual:** `R_PDE_max = 0.011243` (internal residual limit `0.05`)
- **Disjoint calibration/test split SHA-256:** `dec503237f9f6750a0142ef851de406c19451655eb39a344312e2cea7d56863e`
- **Certificate JSON SHA-256:** `8ad345c96f6751feef85bda0ad1fe9301d675072d2454a346e39a89d4036638c`
- **Upstream CAD source (`.step`):** `medical_hip_stem_taper.step` (SHA-256: `e1af9605341cc204c9cba56d0f96553f7ddb56ce97a8b2334f3fc2e3bc81ca8e`)
- **Volumetric mesh:** `C3D10` — `12304` nodes, `7073` elements, $h_{\max} = 1.0\;\text{mm}$

## Verification-Required Diagnostics
- `V50_OOD_GEOM_FEATURE: g=1.067 outside [1.099, 1.337]`
- `V50_OOD_SPECTRAL_GEOMETRY: d_spec=177.020 > 3.0`

## 95% Conformal Prediction Intervals (ŷ ± q_95%)
| QoI | Prediction ŷ | ± q_95% | Clamped 95% Interval | Norm. ½-Width | Held-Out Test Coverage |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `D_max` | 0.0 | ±0.0023996106449607948 | [0.0, 0.0047992212899215896] | 4.80% | 100.0% Held-out (n=50) |
| `K_eq_mpa_sqrt_mm` | 29.17705855117284 | ±0.7775209113640624 | [28.40989563183442, 29.964937454562545] | 2.66% | 100.0% Held-out (n=50) |
| `delta_K1_margin` | 0.30556160434521845 | ±0.007960418080712545 | [0.29770486013394426, 0.31362569629536935] | 2.61% | 100.0% Held-out (n=50) |
| `peak_force_n` | 5358.654843159281 | ±58.069155003272044 | [5300.9003126161515, 5417.038622622696] | 1.08% | 100.0% Held-out (n=50) |

## Fracture & NASGRO Fatigue Criteria (ΔK₁)
- $K_{\text{eq}} = 11.4824\;\text{MPa}\sqrt{\text{m}}$ vs $K_{\text{Ic}} = 65.0\;\text{MPa}\sqrt{\text{m}}$
- Applied range vs threshold: $\Delta K_{\text{app}} = 10.3341\;\text{MPa}\sqrt{\text{m}}$ vs $\Delta K_{\text{th}}(R) = 2.8511\;\text{MPa}\sqrt{\text{m}}$ (material $R \to 1$ parameter $\Delta K_1 = 2.2\;\text{MPa}\sqrt{\text{m}}$)
- Active propagation: `True` • Unstable fracture: `False`

## Applied Boundary Conditions (B-Rep)
- `STEM_FIXED` → `fixed`
- `TAPER_SLAVE` → `mortar`
- `TAPER_MASTER` → `mortar`
- `HEAD_LOAD` → `pressure`
- `FREE_SURFACE` → `free`
