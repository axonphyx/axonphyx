# AXONPHYX V3.0 Public Evidence Bundle (Phases 0 to 2c)

Release tag in core repository: `axonphyx-v3.0-campaign-proxy` (frozen algorithmic commit `883e52b`, documentation closure commit `f1d9ebe`).
Verified maturity scope: `TRL 4 (hardened + Type A physical validation)` on `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `third_party_independent_auditor = false`, `asme_vv40_formal_certification = false`, `sealed_v2_test_accessed = false`).

This directory publishes the four unretouched V3.0 raw JSON verdict files, the raw closure report (`V3_PHASE0_2_VERDICTS.md`), the consolidated SHA-256 manifest covering published V2.4 and V3.0 artifacts (`v3_0_release_sha256.txt`), and its OpenTimestamps proof (`v3_0_release_sha256.txt.ots`). No proprietary solver source code, compiled binaries, neural weights, or implementation reference documents are distributed here.

## Published files

| File | Scope |
| :--- | :--- |
| `../../RELEASE_NOTES_V3_0.md` | Full V3.0 release notes, raw metrics, and documented reserves |
| `V3_PHASE0_2_VERDICTS.md` | Raw closure report from commit `f1d9ebe` (French original) |
| `v3_phase0_benchmark.json` | Phase 0 `log_sn` recalibration and `L0` to `L1` multi-fidelity cascade on `cal_v23` (`n = 239`, `7.465x`) |
| `v3_phase1_parity_validation.json` | Phase 1 `CommandOracleAdapter` parity (`Code_Aster 18.1`, `CalculiX 2.21`) and crash recovery |
| `v3_phase2_checkpoint2b_verdicts.json` | Phase 2b comparative archive (`40000..40009`) exposing `hip_v2` Serve-Gate coupling and Spooles `OMP=4` corruption |
| `v3_phase2_checkpoint2_verdicts.json` | Phase 2c closure verdicts (`50000..50009`, `5/6` gates PASS, documented seed `50003` reserve, live dual-solver `10/10`) |
| `v3_0_release_sha256.txt` | Consolidated SHA-256 manifest covering all published V2.4 and V3.0 public deliverables |
| `v3_0_release_sha256.txt.ots` | OpenTimestamps proof created via `ots stamp` prior to tagging `v3.0.0` (Bitcoin block confirmation pending until mined) |

## Offline verification

Run the standalone Python 3 stdlib verifier from the repository root:

```bash
python3 scripts/verify_v3_0_public_evidence.py
```

Once a Bitcoin block confirms the calendar commitment, you can upgrade and verify the timestamp independently with `opentimestamps-client`:

```bash
ots upgrade demos/07_v3_0_campaign_proxy/v3_0_release_sha256.txt.ots
ots verify demos/07_v3_0_campaign_proxy/v3_0_release_sha256.txt.ots
```
