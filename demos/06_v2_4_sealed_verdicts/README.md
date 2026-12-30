# AXONPHYX V2.4 Sealed Single-Pass Evidence Bundle

Status: sealed and unadjusted (`post_freeze_retuning_allowed = false`, `asme_vv40_formal_certification = false`, `beacon_type = LOCAL_SELF_SEALED_NO_EXTERNAL_BEACON`).

This directory publishes the frozen V2.4 preregistration, blind irreversible single-pass results and lock files for `bolted_clevis_v1_service` (`5/5` PASS) and `hip_v2` (`9/9` PASS), and the SFC2 Ti-6Al-4V Hill'48 MGIS MFront constitutive diagnostic (`MODEL_FORM_DIAGNOSTIC_NOT_BLIND_RD_TO_TD`).

## Published files

| File | Scope |
| :--- | :--- |
| `PREREGISTRATION_V2_4.json` | Frozen V2.4 preregistration manifest (`23` hashed files, root digest `666316ac...`) |
| `V2_4_PHASE2_VERDICTS.md` | Consolidated V2.4 raw verdicts report across Workstreams A, B, and C |
| `v2_4_bolted_single_pass_results.json` | Blind 200-case single-pass results for `bolted_clevis_v1_service` (`f_served = 78.5%`, `3.88x`, `97.5%` cov) |
| `v2_4_bolted_single_pass_lock.json` | Irreversible single-pass lock record for `bolted_clevis_v1_service` |
| `v2_4_hip_single_pass_results.json` | Blind 200 uniform + 64 plastic-boundary single-pass results for `hip_v2` (`H1 = 97.5%`, `Q2 = 96.83%`, `plastic_45` recall `96.0%`) |
| `v2_4_hip_single_pass_lock.json` | Irreversible single-pass lock record for `hip_v2` |
| `v2_4_sfc_hill48_parity_diagnostic.json` | Dual-solver `Code_Aster 18.1 MGIS` vs `CalculiX 2.21` parity (`0.334%` L2) and Hill'48 model-form diagnostic |

## Offline verification

All files in this folder are included in the V3.0 release manifest `../07_v3_0_campaign_proxy/v3_0_release_sha256.txt` and `../SHA256SUMS.txt`. Run from the repository root:

```bash
python3 scripts/verify_v3_0_public_evidence.py
```
