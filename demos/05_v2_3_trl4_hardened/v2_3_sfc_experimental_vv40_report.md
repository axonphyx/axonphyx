# AXONPHYX V2.3 Physical Validation Report — Second Sandia Fracture Challenge (SFC2) — Ti-6Al-4V Sheet Multi-Replicate Dataset

## Scope and Governance Status

This report evaluates a learned elasto-plastic curve surrogate directly against 5 blind physical replicates from the Second Sandia Fracture Challenge (SFC2) — Ti-6Al-4V Sheet Multi-Replicate Dataset (Boyce, B. L. et al. (2016) The second Sandia Fracture Challenge: predictions of ductile failure under quasi-static and moderate-rate dynamic loading. Int. J. Fract. 198:5-100; archived in Farsi, Bouziani & Ham (Zenodo 10.5281/zenodo.21251671, MIT).). Experimental uncertainty uses GUM Type A multi-replicate statistics (TYPE_A_MULTI_REPLICATE_EXPERIMENTAL, ddof=1). This work follows ASME V&V 20 and ASME V&V 40 methodology for TRL 4 (hardened + Type A physical validation) on Linux x86_64 and does not claim formal ASME V&V 40 regulatory certification (asme_vv40_formal_certification = False).

## Model Selection and Compute Telemetry

Selected model on synthetic FEA validation split (zero experimental leakage): SFCARDGPModel. Peak GPU memory during FP32 neural training: 1.257 GiB.

| Model | Val RMSE (N) |
|---|---:|
| SFCNeuralCurveSurrogate | 13.41 |
| SFCARDGPModel | 0.55 |

## Direct Validation Against Physical Replicates (Raw Unadjusted Verdicts)

Against the physical replicate mean D_bar across 10 pre-necking displacement checkpoints, SFCARDGPModel records a mean relative error of 1.34% (max 1.89%), with 10/10 checkpoints inside the triangle validation bound U_val_surr_95 = U_val_fea_95 + hw_conf_95 (max |E|/U_val_surr_95 = 0.86).

Against the 5 individual physical coupons under the non-double-counted prediction bound U_pred_95 = t_{0.975, n-1} * sqrt(s_D^2 * (1 + 1/n) + u_num^2) + hw_conf_95, 2/5 full replicate curves lie simultaneously inside the envelope (pointwise coverage 74.0%).

Surrogate-vs-FEA discrepancy on the nominal specimen stays at 0.001% mean (0.002% max; all checkpoints within conformal band: True).

## OOD and Post-Peak Fracture Safety Gate (Invariant #4)

On 50 out-of-distribution geometry, material, and post-peak displacement probes, the domain gate invalidated conformal intervals on 50/50 cases (100.0%, 0 escapes).

## Sensitivity and Methodology Disclosures

### Input Uncertainty Budget (`u_input`) vs Measured Experimental Spread (`s_D`)

Because individual coupon micrometer measurements are not included in the archived Zenodo CSV (`10.5281/zenodo.21251671`), standard ASTM E8 machining tolerances (`sigma = 0.025 mm` on `thickness_mm` and `gage_width_mm`) were propagated into the input uncertainty budget `u_input`. This geometric term contributes `188.8 N` in RSS (`168.9 N` from thickness and `84.2 N` from gauge width), bringing total `u_input` to `220.9 N` at `u = 1.00 mm` once combined with material yield and modulus uncertainty (`sigma_y0` and `E`, `116.4 N`). Because this Type B geometric budget is nearly twice the measured specimen-to-specimen dispersion across the 5 blind TD replicates (`s_D = 121.1 N` at `u = 1.00 mm`, `u_D_mean = 54.2 N`), the mean validation bound `U_val_surr_95` (`456.5 N` at `u = 1.00 mm`) is wider than the non-double-counted individual coupon prediction bound `U_pred_individual_95` (`370.1 N`).

Sensitivity without geometric tolerances: retaining only material uncertainty (`sigma_y0`, `E`) together with `u_D_mean` and `u_num` lowers `U_val_95` to `256.9 N` (~257 N) at `u = 1.00 mm`, which falls below the `+392.2 N` surrogate comparison error (`+392.5 N` for FEA). The sign-crossing residual across the pre-necking window (`-377.8 N` FEA / `-377.6 N` surrogate at `u = 0.30 mm` to `+392.2 N` at `u = 1.00 mm`) reflects real rolled Ti-6Al-4V RD/TD sheet anisotropy not captured by an isotropic J2 Voce hardening law.

### Roache GCI Refinement Sensitivity

The 3-level C3D10 mesh sequence (`L1 = 2,113`, `L2 = 3,562`, `L3 = 7,683` tetrahedra) yields effective refinement ratios `r21 = 1.19` and `r32 = 1.29`, slightly below the indicative `1.3` ASME V&V 20 guideline, with weak non-monotone oscillation across L1/L2/L3 (`20,344.9 -> 20,345.4 -> 20,344.7 N` at `u = 0.30 mm`) and `p_observed = 0.50`. Applying a conservative non-asymptotic safety factor `F_s = 3.0` instead of `1.25` increases `max_gci_rel_pct` from `0.070%` to `0.17%`, with no impact on `U_val_95` because `u_num` (`3.77 N` at `F_s = 1.25`, `9.05 N` at `F_s = 3.0`) remains roughly two orders of magnitude below `u_input` and `u_D`.
