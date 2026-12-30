# AXONPHYX V3.0 (Phases 0 to 2c)

Release `v3.0.0` publishes the unretouched verification evidence for AXONPHYX V3.0 (`axonphyx-v3.0-campaign-proxy`, frozen algorithmic commit `883e52b`, closure commit `f1d9ebe`) together with the preceding sealed V2.4 verdicts (`axonphyx-v2.4-closed`).

Verified maturity remains `TRL 4 (hardened + Type A physical validation)` on `linux_x86_64_airgapped` (`asme_vv40_formal_certification = false`, `third_party_independent_auditor = false`, `industrial_pilot = false`, `wsl2_live_verified = false`, `sealed_v2_test_accessed = false`). The detailed V3.0 scientific and technical reference is kept outside this public showcase repository and is available upon technical request.

## What changed since v2.3.0

### V3.0 Phase 0: multi-fidelity L0 to L1 cascade (`bolted_clevis_v1_service`)

- Lowered the configurable `log_sn` floor from `-6.0` (preserved as the V2.3 default) to `-8.5` and added a parameter-only `L0` ARD GP (30 analytical descriptors, zero meshing, zero FEA) ahead of `L1` (`M1 Code_Aster` tie pre-solve plus 24D residual GP) under a union-bound error budget (`alpha_L0 = 0.025`, `alpha_L1 = 0.025`).
- On 5-fold cross-validation over `cal_v23` (`n = 239`, `zero_test_200_access = true`): mean `L0` latency `1.331 ms`, mean fast-path time `T_fast` reduced from `6.3482 s` to `0.962 s`, `f_served = 86.61%` (`84.52%` `L0` / `2.09%` `L1`), net speedup `7.465x` (up from `3.713x` in V2.4), simultaneous coverage `98.07%`, `0` wasted `L1` calls on OOD probes, and `100%` Invariant 4 invalidation.
- Under a stricter `5%` diagnostic tolerance on `cal_v23`, `f_served` drops to `0.0%` (`239/239` fail-closed).

### V3.0 Phase 1: solver-agnostic `CommandOracleAdapter` and crash-safe journaling

- Added template deck materialization (`mustache`, CalculiX `*PARAMETER`, Code_Aster `.comm`) with per-run SHA-256 hashing and process-isolated execution (`shell=False`, process-group `SIGKILL` timeout, `0` GPL/LGPL imports across `74` core Python files).
- Verified parity against native runs: `1.25e-12` max relative difference on `Code_Aster 18.1` (`bolted_clevis_m1_tie`), `0.0` bit-for-bit on `CalculiX 2.21` (`datacenter_316L_manifold`), and `2.07e-7` force / `3.71e-10` `u_max` inter-solver parity on `SFC2_L2` (7,574 nodes, MED identity `7.11e-15 mm`), with `0` errors and `0` warnings.

### V3.0 Phase 2c: cold-start online campaign proxy (`OnlineCampaignEngine`)

- Added CPU-only (`0.0 GiB` GPU VRAM) cold-start campaign acceleration combining `OnlineARDGP`, OAS Mahalanobis plus bounded Hotelling `T²` OOD gating, `D_train ∩ D_cal = ∅` physical separation, a `D_train`-only closed-form LOO admissibility gate (`>= 0.65`), random audit probes with a Clopper-Pearson circuit breaker, and `SEQUENTIAL_ACI` diagnostic mode.
- Closed Checkpoint 2c across 10 unseen seeds (`50000..50009`, `rel_tol = 10%`, `n_init_cal = 25`):
  - `sfc2` (`N = 280`, `d = 6`): `96.29%` pooled coverage (`2,316` served), `5.79x` mean net speedup (`5.76x` median), `0` OOD leaks. PASS.
  - `datacenter` Option B (`N = 440`, `d = 9`): `96.95%` pooled coverage (`3,407` served), `4.87x` mean net speedup (`5.19x` median), `0` OOD leaks. Coverage PASS, documented reserve on mean speedup (`-0.135x` below `5.0x` gate).
  - High-dimensional / independent-remeshing families (`hip_v2` `d = 10`, `bolted_clevis` `d = 13`, `bolted_clevis_mf_m1`): fail-closed (`0%` to `0.94%` served, `0` OOD leaks, `0` Invariant 4 violations).
  - Live dual-solver integration (`N = 60` each, injected crash and truncated JSONL repair at step 50): `Code_Aster 18.1` `1.46x` (`10/10` spot-checks, `max_rel_err = 1.39%`) and `CalculiX 2.21` `1.50x` (`10/10` spot-checks, `max_rel_err = 0.020%`), both `0` errors and `0` warnings.
- Discovered and mitigated a silent multi-thread corruption in Ubuntu `/usr/bin/ccx 2.21` Spooles under `OMP_NUM_THREADS=4` (`5/30` runs corrupted up to `+1030%` on `sigma_p99` with `rc == 0`, `0 *ERROR`, `0 *WARNING`). Enforcing `OMP_NUM_THREADS=1`, `CCX_NPROC_STIFFNESS=1`, and `CCX_NPROC_EQUATION_SOLVER=1` reduced anomalies to `0/30`.

### V2.4 sealed milestones included in this showcase update

- `bolted_clevis_v1_service` (`5/5` PASS on 200 blind disjoint cases): `f_served = 78.5%` (`157/200`, `3.88x` speedup; pure-relative `10%` comparator `25.0%`), `97.5%` simultaneous coverage, `300/300` OOD rejected.
- `hip_v2` (`9/9` PASS on 200 uniform + 64 plastic-boundary cases): `H1 = 97.5%`, `Q2 = 96.83%` (`98.41%` served), `plastic_45` PEEQ recall `96.0%` (`48/50`, `2` FN), elastic FPR `0.0%` (`0/185`), `300/300` OOD rejected.
- SFC2 Ti-6Al-4V Hill'48 MGIS MFront diagnostic (`0.334%` dual-solver `F(u)` L2 parity): removes TD yield-onset offset (`-51.05 N` vs `-451.83 N`) while increasing post-yield overprediction (`+745.21 N`), confirming rolled Ti-6Al-4V requires directional or distortional hardening.

## Known reserves and limitations

1. Single Checkpoint 2c reserve (`datacenter` seed `50003`): one clean calibration point (`V21-D-CA-0078`, `|z| = 4.01`) locked the exact split-conformal quantile `q_cal = max(D_cal)` while `n_cal <= 38`, lowering seed `50003` speedup to `2.04x` and bringing 10-seed mean speedup to `4.87x` (`5.19x` median; `5.18x` mean on the other 9 seeds). Left unretuned by policy. Long campaigns (`N >= 800..1,000`) should start at `n_init_cal = 39`.
2. Finite-pool benchmark scope: Phase 2 dev, 2b, and 2c seeds draw permutations from the same four finite FEA pools (280 to 500 cases), measuring Monte Carlo split generalization rather than out-of-dataset generalization.
3. `SEQUENTIAL_ACI` drift lag: `hip_v2_drift_aci` recorded `79.85%` pooled coverage across `918` served cases under rapid nonlinear drift and is labeled as a diagnostic mode without finite-sample exchangeability guarantees.
4. Deferred items: Phases 3 and 4 remain frozen; four minor V3.1 hygiene items (skipping refits after circuit-breaker latch, `parse_float` overflow check in `journal.py`, unifying `-30/+30` vs `-35/+35` log-clipping bounds, and aligning residual `OMP_NUM_THREADS=4` overrides in Phase 1 validation script) are documented without modifying frozen commit `883e52b`.

## Cryptographic sealing and offline verification

All published V2.4 and V3.0 deliverables are hashed in `demos/07_v3_0_campaign_proxy/v3_0_release_sha256.txt` and stamped via OpenTimestamps in `demos/07_v3_0_campaign_proxy/v3_0_release_sha256.txt.ots` (submitted to Bitcoin calendars; Bitcoin block confirmation status is `pending` at release publication until mined and upgraded with `ots upgrade`).

Raw V3.0 verdict JSON SHA-256 digests:

```text
62dc23ae2714bcea00e63ef63643e3fa0fd4d1aac18515ebf432cac283733ff9  demos/07_v3_0_campaign_proxy/v3_phase0_benchmark.json
1e479b4b09c66709fdaa321a97dc239e0df54c7e8dc5d2b1aaa8ec29eb1a079b  demos/07_v3_0_campaign_proxy/v3_phase1_parity_validation.json
75eb9623c101b5e0c389772b350f46d59ff4f9660cac82343c45409842115b06  demos/07_v3_0_campaign_proxy/v3_phase2_checkpoint2b_verdicts.json
cb2d8972bed3d38ac60a93232d3af69185990a396add4fa1a6c0bcc68eca09c3  demos/07_v3_0_campaign_proxy/v3_phase2_checkpoint2_verdicts.json
```

Verify locally with `python3 scripts/verify_v3_0_public_evidence.py`, `python3 scripts/verify_v2_3_public_evidence.py`, and `python3 scripts/verify_benchmarks.py`.
