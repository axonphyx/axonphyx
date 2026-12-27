# AXONPHYX V2.3 — TRL 4 (hardened + Type A physical validation)

## Scope & Environment

- **Maturity scope:** `TRL 4 (hardened + Type A physical validation)`
- **Verified OS target:** `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `wsl2_live_verified = false`, `third_party_independent_auditor = false`)
- **Regulatory boundary:** Methodology follows ASME V&V 20 and ASME V&V 40 principles; no formal ASME V&V 40 regulatory certification is claimed (`asme_vv40_formal_certification = false`).
- **Licensing & runtime isolation:** Zero GPL runtime imports across all 59 checked files; air-gapped Docker build and execution verified under `--network=none`.

---

## Summary of Changes

### 1. V2.2 Technical Debts Closed (Lot A)

- **Registry & OS scope sync (Debt 2A):** `family_registry.py` is synchronized against sealed JSON artifacts with explicit OS scope bounds, enforced by `test_registry_json_consistency.py`.
- **`hip_v2` retraining and stratified conformal calibration (Debt 2B):**
  - Clean `M = 5` ensemble retraining (peak VRAM `0.42 GiB`) and stratified conformal calibration on `cal_420` (`alpha_per_stratum = [0.04, 0.04, 0.025]`).
  - Blind irreversible single-pass (`test_200`, frozen `PREREGISTRATION_V2_3_HIP.json`):
    - Global H1 accuracy: **98.5%** (`197/200`; neck fillet 30–38°: `97.4%`, stem 38–45°: `100.0%`).
    - Simultaneous conformal coverage: **98.0%** (`boot_p05 = 96.5%`); **Q2 stratum reaches 100.0%** (`58/58`, `boot_p05 = 100.0%`), resolving the V2.2 Q2 under-coverage (`86.58%`).
    - OOD safety: **300/300** probes flagged (`0` silent failures, Invariant #4 verified).
  - **Raw unadjusted plastic initiation verdict (`tau = 1e-4`):** `peeq_recall_ge_90_and_fpr_le_3 = false` (`6/7 = 85.7%` recall, 1 FN, elastic FPR `0.52% = 1/191`, Clopper-Pearson 95% CI `[42.1%, 99.6%]`). Kept raw without post-freeze retuning.
- **`bolted_clevis_v1_service` mixed tolerance & fresh calibration (Debt 2C):**
  - Mixed tolerance applied to `u_max_mm` (`max(10%, 10 um)`) while keeping `sigma_p99_bracket_mpa` strictly at `10%` relative.
  - Fresh disjoint `cal_v23_240` (`239/240` Code_Aster convergences; non-convergence `V23BC-CA-0142` documented).
  - Blind irreversible single-pass (`test_200`, `200/200` convergences, frozen `PREREGISTRATION_V2_3_BOLTED.json`) passes **4/4 gates**:
    - Served fraction: **37.5%** (`75/200`, campaign speedup `1.497x`, vs `7.0%` under pure 10% relative comparator and `0.0%` in V2.2).
    - Simultaneous in-domain coverage: **98.49%** (`196/199`, `boot_p05 = 96.98%`; `S_low = 100.0%`, `S_high = 97.35%`; ID-FAR `0.5%`).
    - OOD safety: **300/300** probes flagged (`0` silent failures, Invariant #4 verified).

### 2. Type A Multi-Replicate Physical Validation on SFC2 (Lot B)

- **Dataset:** Second Sandia Fracture Challenge (SFC2) Ti-6Al-4V sheet (Boyce et al. 2016, DOI `10.1007/s10704-016-0089-7`; Zenodo MIT archive `10.5281/zenodo.21251671`).
  - 5 disjoint RD replicates used strictly for Voce hardening calibration.
  - 5 blind TD replicates (`n = 5`, `TYPE_A_MULTI_REPLICATE_EXPERIMENTAL`, `ddof = 1`) evaluated over the uniform pre-necking window `[0.30, 1.00] mm` (rows `<= 0.239 mm` excluded due to shared aligned elastic toe `s_D == 0` in archived CSV).
- **Layer 1 (Dual FEA oracle & GCI):**
  - Pure-CLI `sfc_specimen.py` co-localized `C3D10`/`TETRA10` meshes (`.msh`/`.med` nodal identity `7.11e-15 mm`, 0 GPL imports).
  - Mesh convergence `L1 -> L2 -> L3`: `max_GCI_fine = 0.070%` (`0` errors, `0` warnings).
  - CalculiX 2.21 vs Code_Aster 18.1 parity on L2: `0.405%` L2 discrepancy on `F(u)` (`corr = 0.999995`), `0.010%` L2 on nodal `U` (`corr = 1.000000`), Code_Aster `VmPeak = 1.58 GiB`.
  - ASME V&V 20 Type A check vs blind TD mean `D_bar`: `1.34%` mean relative error, `10/10` checkpoints within `U_val,95` (`max |E|/U_val,95 = 0.86`).
- **Layer 2 (Direct surrogate validation on physical replicates):**
  - Synthetic FEA-only DOE (`280/280` L2 runs, zero experimental leakage, `cal_120` i.i.d. uniform).
  - Unbiased selection on `val_32` picks `SFCARDGPModel` (`RMSE = 0.55 N`, `0.010%` max rel. err.) over `SFCNeuralCurveSurrogate` (`M = 5` FP32, `RMSE = 13.41 N`, `0.305%` max rel. err., peak VRAM `1.257 GiB`).
  - Direct evaluation against blind TD replicates: `1.34%` mean relative error vs `D_bar` (`10/10` within `U_val_surr_95 = U_val_fea_95 + hw_conf_95`, `max |E|/U_val_surr_95 = 0.86`), `2/5` individual replicate curves simultaneously covered (`74.0%` pointwise), and **50/50** OOD/post-peak probes invalidated (`0` escapes, Invariant #4).

### 3. Runtime Wiring & Verification (Lot C)

- `inference_engine.py`, `surface_fields.py`, and `checkpoints_manifest.json` wired to `checkpoints/v2_3/*` with live mixed tolerance `max(tol, 10 um)`, verified by `test_v2_3_runtime_wiring.py`.
- Full gate suite green: `check_fast_constraints.py --with-tests` (PASS), `verify_full_bundle.sh` (`368/368` historical OTS SHA-256 intact, `26/26` V2.3 checkpoints verified, `57/57` unit tests, live PDF 1.4 report in `12.26 ms`), `test_scientific_vv_invariants.py` (`8/8`), and offline Docker build/run smoke tests (`GET /`, `GET /api/health`, `POST /api/predict` Invariant #4, `POST /api/report/pdf`).

---

## Known Limitations & Audit Disclosures

1. **SFC2 `u_input` vs experimental spread (`s_D`) and GCI sensitivity:**
   - Because individual coupon dimensions are not reported in the archived Zenodo CSV, nominal ASTM E8 machining tolerances (`sigma = 0.025 mm` on thickness and gage width) were propagated into `u_input`. This geometric term accounts for `188.8 N` out of `u_input = 220.9 N` at `u = 1.00 mm`, nearly twice the observed TD replicate spread (`s_D = 121.1 N`), which makes `U_val_surr_95` (`456.5 N`) wider than `U_pred_individual_95` (`370.1 N`) at `u = 1.00 mm`.
   - Without geometric tolerance propagation, `U_val_95` drops to ~`257 N` at `u = 1.00 mm`, below the `+392.2 N` discrepancy. The sign-crossing residual (`-377.8 N` at `0.30 mm` to `+392.2 N` at `1.00 mm`) and the `2/5` simultaneous individual replicate coverage reflect actual Ti-6Al-4V RD/TD anisotropy under an isotropic J2 hardening law.
   - Mesh refinement ratios (`r21 = 1.19`, `r32 = 1.29`) sit slightly below the ASME V&V 20 guideline of `1.3` with mild L1/L2/L3 oscillation (`p_observed = 0.5`). Using a conservative `F_s = 3.0` instead of `1.25` increases `max_GCI_fine` from `0.070%` to `0.17%`, with negligible effect on `U_val_95`.
2. **`hip_v2` PEEQ statistical power & Q2 width trade-off:**
   - Plastic initiation prevalence (`PEEQ > 1e-4`) is asymmetric across uniform draws: `20.8%` in `val_120` (`25/120`), `6.2%` in `cal_420` (`26/420`, recall `92.3%` at `0.0%` FPR), and `3.5%` in `test_200` (`7/200`). With `n_pos = 7`, a single FN drops recall from `100%` to `85.7%`, making the `>= 90%` threshold unreachable without `7/7`.
   - Tightening Q2 to `alpha = 0.025` secures `100%` coverage at the cost of wider intervals (median relative half-width `7.6%` on `u` on `test_200`; `8.04%` on `cal_420`, where `16.4%` of Q2 cases pass a strict `7.5%` service gate), conservatively routing uncertain Q2 cases back to FEA.
3. **`bolted_clevis_v1_service` execution wrapper & raw GP under-dispersion:**
   - Single-pass evaluation used `v2_3_bolted_single_pass_exec.py` solely to wire `spread_vecs=sigma_gp` into `score_bolted_clevis_ood` without modifying any frozen preregistered script, threshold, or checkpoint.
   - High conformal scaling factors (`q_low = 24.93`, `q_high = 22.32`) show that raw GP variance is under-dispersed prior to calibration. Conformal calibration preserves safety (`98.49%` coverage) at the expense of routing `62.5%` of cases to Code_Aster; improving native GP uncertainty calibration is a primary V3 lever to increase `f_served`.
4. **Cryptographic anchoring status:**
   - Single-pass lock files (`v2_3_hip_single_pass_lock.json`, `v2_3_bolted_single_pass_lock.json`) are recorded as `LOCAL_SELF_SEALED_NO_EXTERNAL_BEACON` at run completion and are anchored externally via OpenTimestamps on `manifests/v2_3_release_sha256.txt` at tag `v2.3`.
