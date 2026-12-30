# AXONPHYX V2.4 Phase 2 raw verdicts

Status: sealed and unadjusted (`post_freeze_retuning_allowed = false`, `asme_vv40_formal_certification = false`, `beacon_type = LOCAL_SELF_SEALED_NO_EXTERNAL_BEACON`).

Preregistration root digest: `666316ac91a675333a10586f46539ebc65f17dbd22e4d1f71fdac567163efd22` in `docs/PREREGISTRATION_V2_4.json` (23 frozen V2.4 files intact; 7/7 frozen V2.3 Bolted and 13/13 frozen V2.3 Hip files intact).

## Scope and integrity checks

All V2.4 calibrators were frozen from existing validation and calibration splits prior to generating any blind test case. Blind evaluation ran as a single irreversible pass per workstream, locked on disk against re-execution.

- Frozen manifests verified intact: `docs/PREREGISTRATION_V2_3_BOLTED.json` (7/7), `docs/PREREGISTRATION_V2_3_HIP.json` (13/13), `docs/PREREGISTRATION_V2_4.json` (23/23).
- Static and V&V gates verified after completion: `scripts/check_fast_constraints.py --with-tests` (0 GPL across 62 source files, strict JSON valid, Markdown zero-LaTeX valid), 8/8 V2.4 unit and lock tests, and 8/8 invariants in `modelb-platform/gates/test_scientific_vv_invariants.py`.
- Pre-existing inference bug fixed prior to freeze: `src/axonphyx/app/inference_engine.py` (`pr_m["strata"][0]`) and synchronized 10% mixed-tolerance unit tests (`tests/unit/test_local_ui_and_be_report.py`, `tests/unit/test_p2s3_cockpit_batch_pdf.py`, 10/10 pass).

## Workstream A: bolted_clevis_v1_service (5/5 pass)

Source: `results/v2_4_bolted_single_pass_results.json`, lock `results/v2_4_bolted_single_pass_lock.json`. V2.3 baseline column comes verbatim from sealed V2.3 blind `test_200` (`results/v2_3_bolted_single_pass_results.json`).

The V2.3 escalation rate of 62.5% came from a 10x scaling factor (`band = 0.10 * |y_hat|`) combined with unweighted joint score contamination between `sigma_p99_bracket_mpa` and `u_max_mm`. Applying per-QoI out-of-fold variance weighting (`weights = {u_max_mm: 8.5327, sigma_p99_bracket_mpa: 3.0996}`, `eps_qoi = {0.01, 0.08}`) without retraining the GP reduced the conformal quantiles from `q_low = 24.93, q_high = 22.32` to `q_low = 1.9860, q_high = 1.7862`.

Blind evaluation ran on 200 newly generated disjoint cases (744 prior cases excluded, minimum normalized distance 1.3581, 0 oracle non-convergences).

| Metric | V2.3 blind test_200 | V2.4 preregistered gate | V2.4 blind raw result | Verdict |
|---|---:|---:|---:|---|
| Served fraction (mixed 10% / 10 um) | 37.5% (75/200) | >= 65.0% | 78.5% (157/200) | PASS |
| Served fraction (pure relative 10% comparator) | 7.0% | reported only | 25.0% | INFO |
| Campaign speedup vs oracle | 1.497x | reported only | 3.879x | INFO |
| Simultaneous coverage (in-domain) | 98.49% (196/199, Wilson [95.66%, 99.49%]) | >= 94.0% | 97.5% (195/200, Wilson [94.28%, 98.93%]) | PASS |
| Bootstrap n=200 p05 coverage | 96.98% | >= 91.0% | 95.5% | PASS |
| Stratum S_low coverage | 100.0% | >= 92.0% | 98.75% (79/80) | PASS |
| Stratum S_high coverage | 97.35% | >= 92.0% | 96.67% (116/120) | PASS |
| OOD detection (300 adversarial probes) | 300/300 (0 silent, CP95 UB 1.22%) | 0 silent | 300/300 (0 silent, CP95 UB 1.22%) | PASS |
| Invariant 4 OOD invalidation | True (0.5% ID far-OOD) | 100% | True (0.0% ID far-OOD) | PASS |

Escalation breakdown by QoI on the 200 blind cases: 21.5% escalated on `u_max_mm` and 0.0% on `sigma_p99_bracket_mpa`. Under the stricter pure-relative 10% tolerance without the 10 um absolute floor, served fraction remains 25.0% because low-displacement pinned cases sit near the absolute floor.

## Workstream B: hip_v2 (9/9 pass)

Source: `results/v2_4_hip_single_pass_results.json`, lock `results/v2_4_hip_single_pass_lock.json`. V2.3 baseline column comes verbatim from sealed V2.3 blind `test_200` (`results/v2_3_hip_single_pass_results.json`).

Two separate fixes were frozen from `val120` and `cal420` without retraining the 5-seed deep ensemble:
1. Local-scale Mondrian conformal calibration using pooled relative ensemble RMS across coupled QoIs (`scale_mode = "pooled_rms"`, `eps = [0.015, 0.015]`, `alpha = [0.04, 0.04, 0.035]`, `quantiles = [0.9921, 1.3654, 1.6016]`).
2. Margin-safe PEEQ yield-onset screening (`k_ens = 0.0`, `tau = 2.9155e-5` vs the V2.3 zero-margin threshold `1.0e-4`).

Blind evaluation ran on two disjoint sets (2,052 prior geometries excluded, 0 solver failures): 200 uniform in-domain cases (`test_v24_200`) and 64 in-domain plastic-boundary cases yielding 50 true plastic positives above `peeq_gp_max > 1e-4` (`plastic_45`, zero cherry-picking).

| Metric | V2.3 blind test_200 | V2.4 preregistered gate | V2.4 blind raw result | Verdict |
|---|---:|---:|---:|---|
| Global H1 accuracy (n=200) | 98.5% (197/200; 30-38 deg: 97.41%, 38-45 deg: 100.0%) | >= 92.0% | 97.5% (195/200; 30-38 deg: 96.84%, 38-45 deg: 98.10%) | PASS |
| Global conformal coverage (n=200) | 98.0% (Wilson [94.97%, 99.22%], p05 = 96.5%) | >= 95.0% (p05 >= 92%) | 96.0% (Wilson [92.31%, 97.96%], p05 = 93.5%) | PASS |
| Q2 median relative half-width u_max | 7.60% (n=58, sigma_p99: 5.91%) | < 7.0% and < 7.5% | 6.67% (n=63, sigma_p99: 4.87%) | PASS |
| Q2 simultaneous coverage | 100.0% (58/58, Wilson [93.79%, 100.0%], p05 = 100.0%) | >= 95.0% (p05 >= 90%) | 96.83% (n=63, Wilson [89.14%, 99.13%], p05 = 92.06%) | PASS |
| Q2 served fraction at 7.5% threshold | 0.0% (0/58, flat 7.60% > 7.5%) | reported only | 98.41% (global: 99.5%) | INFO |
| Dedicated plastic_45 PEEQ recall (50 pos) | not run in V2.3 (uniform had 7 pos) | >= 93.0% | 96.0% (48/50, 2 FN, CP95 [86.29%, 99.51%]) | PASS |
| Uniform test_200 PEEQ recall | 85.71% (6/7, 1 FN, CP95 [42.13%, 99.64%]) | reported only | 100.0% (13/13, CP95 [75.29%, 100.0%]) | INFO |
| Uniform test_200 elastic FPR | 0.52% (1/191, CP95 [0.01%, 2.88%]) | <= 3.0% | 0.0% (0/185, CP95 [0.0%, 1.97%]) | PASS |
| OOD detection (300 probes) and Inv 4 | 300/300 (0 silent, Inv 4 true) | 0 silent, Inv 4 true | 300/300 (0 silent, Inv 4 OOD and bracket true) | PASS |

Two false negatives remain in `plastic_45` (48/50 recall, Clopper-Pearson 95% lower bound 86.29%), showing that the ensemble still misses roughly 4% of borderline yield-onset cases near the `1e-4` PEEQ boundary.

## Workstream C: SFC2 Ti-6Al-4V Hill'48 and GUM Type B

Sources: `results/v2_4_offline_verification.json` and `results/v2_4_sfc_hill48_parity_diagnostic.json` (executed via `scripts/v2_4_sfc_hill48_exec.py` using Code_Aster 18.1 MGIS MFront 5.1.0 without altering any file hashed in `docs/PREREGISTRATION_V2_4.json`).

Classification: `MODEL_FORM_DIAGNOSTIC_NOT_BLIND_RD_TO_TD`. Because `R22 = 1.020205` is calibrated from the measured TD/RD onset force ratio at `u = 0.30 mm`, this run is a constitutive model-form and dual-solver parity diagnostic, never a blind RD to TD validation.

Solver capability disclosure: standard Ubuntu `/usr/bin/ccx` 2.21 does not parse Abaqus `*POTENTIAL` (it emits `*WARNING` and falls back to isotropic J2) and does not link `libdl` for dynamic MFront UMAT libraries. Code_Aster 18.1 runs native 3D orthotropic Hill'48 + Voce through MGIS MFront (`mfront --obuild --interface=generic` and `COMPOR_MFRONT`), using the TFEL/MFront Lemaître-Chaboche convention (`TFEL/Material/Hill.hxx`, where `H_F = H_abq = 0.480391`, `H_G = F_abq = 0.480391`, `H_H = G_abq = 0.519609`).

### Dual-solver L2 parity (7,574 nodes, 3,562 C3D10 elements)

| Parity check | Force curve L2 rel err | Force corr | Nodal u L2 rel err | Nodal u corr | Solver errors / warnings | Invariant 1 |
|---|---:|---:|---:|---:|---|---|
| Isotropic limit (R22 = 1.0): CCX vs Aster MGIS | 0.398% | 0.999999 | 0.022% | 1.000000 | CCX 0/0, Aster 0/4 | PASS |
| Hill'48 TD (R22 = 1.020205): Aster MGIS vs CCX uniaxial TD-equiv | 0.334% | 0.999999 | 0.062% | 1.000000 | CCX 0/0, Aster 0/4 | PASS |

The simulated Code_Aster Hill'48 TD/RD force ratio spans `[1.01977, 1.02091]` across `u in [0.30, 1.00] mm`, matching the input `R22 = 1.020205`.

### Constitutive model-form and GUM Type B diagnostic

1. Input uncertainty recalibration (`u_input`): replacing the V2.3 conservative `1-sigma = 0.025 mm` assumption with GUM Type B rectangular half-width `0.025 / sqrt(3)` reduced `max(u_input)` from 220.91 N to 151.12 N (mean) and 115.55 N (without geometric tolerance). Under both bounds, model-form bias remains detected against the 5 experimental TD coupons.
2. Yield onset vs post-yield hardening on TD (`D_bar_n`, n = 5): at `u = 0.30 mm`, isotropic J2 underpredicts TD by -451.83 N while Hill'48 reduces the discrepancy to -51.05 N (-0.25%). At `u = 1.00 mm`, isotropic J2 overpredicts TD by +304.12 N while Hill'48 increases the overprediction to +745.21 N (+3.58%, mean relative error rising from 1.168% to 2.459%).
3. Physical conclusion: rolled Ti-6Al-4V TD exhibits both higher initial yield stress (`TD/RD = 1.0202` at `u = 0.30 mm`) and lower strain hardening (`TD/RD = 0.9869` at `u = 1.00 mm`) than RD. Single-curve Hill'48 removes the yield-onset offset but cannot capture the sign crossing in the force curve; reproducing both RD and TD simultaneously requires directional or distortional hardening.
