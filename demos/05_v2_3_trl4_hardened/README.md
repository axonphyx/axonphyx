# AXONPHYX V2.3 Public Evidence Bundle

Verified maturity scope: `TRL 4 (hardened + Type A physical validation)` on `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `third_party_independent_auditor = false`, `asme_vv40_formal_certification = false`).

This directory publishes the verbatim JSON preregistrations, blind single-pass results, single-pass lock files, Second Sandia Fracture Challenge (SFC2) Type A physical validation artifacts, and the Bitcoin OpenTimestamps proof from the V2.3 release. No proprietary source code, binaries, or neural model weights are distributed here.

## Published Files

| File | Scope |
| :--- | :--- |
| `../../RELEASE_NOTES_V2_3.md` | Full V2.3 release notes, gate metrics, and audit disclosures |
| `PREREGISTRATION_V2_3_HIP.json` | Frozen blind evaluation protocol for `hip_v2` (`test_200`) |
| `PREREGISTRATION_V2_3_BOLTED.json` | Frozen blind evaluation protocol for `bolted_clevis_v1_service` (`test_200`) |
| `v2_3_hip_v2_val_prefreeze.json` | Pre-freeze calibration and `val_120` / `cal_420` diagnostics for `hip_v2` |
| `v2_3_hip_single_pass_results.json` | Blind irreversible `test_200` results for `hip_v2` (includes raw `peeq` caveat) |
| `v2_3_hip_single_pass_lock.json` | Single-pass execution lock for `hip_v2` |
| `v2_3_bolted_clevis_prefreeze.json` | Pre-freeze mixed-tolerance calibration (`cal_v23_240`, `239/240` converged) |
| `v2_3_bolted_single_pass_results.json` | Blind irreversible `test_200` results for `bolted_clevis_v1_service` (`4/4` gates pass) |
| `v2_3_bolted_single_pass_lock.json` | Single-pass execution lock for `bolted_clevis_v1_service` |
| `v2_3_sfc_data_manifest.json` | SFC2 Ti-6Al-4V Zenodo MIT archive manifest (`5` RD calibration + `5` blind TD replicates) |
| `v2_3_sfc_fea_parity_gci.json` | Layer 1 dual-solver parity (`CalculiX 2.21` vs. `Code_Aster 18.1`) and Roache GCI |
| `v2_3_sfc_experimental_vv40_report.json` | Layer 2 direct surrogate physical validation against blind TD replicates |
| `v2_3_sfc_experimental_vv40_report.md` | Layer 2 audit report with ASME V&V 20 `u_input` vs. `s_D` and GCI sensitivity notes |
| `v2_3_trl45_closure_verification.json` | Consolidated V2.3 closure verification record (`schema_version`: `axonphyx.v2.3.trl4_hardened_closure.v1`) |
| `v2_3_release_sha256.txt` | Full 51-file SHA-256 release manifest (`14` public files verified here; `37` private weights/runtime files omitted) |
| `v2_3_release_sha256.txt.ots` | OpenTimestamps proof confirmed in Bitcoin mainnet block `981831` |

## Offline Verification

Run the standalone Python 3 stdlib verifier from the repository root:

```bash
python3 scripts/verify_v2_3_public_evidence.py
```

If you have the OpenTimestamps CLI (`opentimestamps-client`) and a synced Bitcoin node or calendar access, you can also verify the timestamp independently:

```bash
ots verify demos/05_v2_3_trl4_hardened/v2_3_release_sha256.txt.ots
```
