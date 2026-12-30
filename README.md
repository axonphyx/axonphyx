<p><img src="assets/axonphyx-lockup.png" alt="AXONPHYX" width="260"></p>

# AXONPHYX V3.0

AXONPHYX V3.0 is an offline, air-gapped campaign proxy for parametric finite element analysis (FEA). It wraps existing `Code_Aster 18.1` and `CalculiX 2.21` decks behind an online Gaussian Process surrogate (`OnlineARDGP`), finite-sample conformal uncertainty gating (`OnlineConformalGovernor`), out-of-distribution (OOD) detection, and crash-safe JSONL auditing. The user's mesh, material laws, and external FEA binaries stay unchanged.

Current verified maturity is `TRL 4 (hardened + Type A physical validation)` on `linux_x86_64_airgapped`. Core V3.0 campaign orchestration runs on CPU only (Python 3.10, NumPy 2.2.6, SciPy 1.15.3, `0.0 GiB` GPU VRAM).

This public showcase repository distributes verifiable benchmark decks, sealed AXONPHYX output arrays, unretouched JSON verdict files, cryptographic digests, numerical audit reports, and read-only Python 3 verification scripts. Proprietary solver source code, compiled binaries, neural weights, and third-party `.stp` CAD files are not distributed here. The detailed V3.0 scientific and technical reference is available upon technical request.

## Governance and scientific boundaries

Every governance flag below comes from the closed V3.0 repository state (`axonphyx-v3.0-campaign-proxy`, frozen algorithmic commit `883e52b`, documentation closure commit `f1d9ebe`, branched from `axonphyx-v2.4-closed` at `0e4bffc`).

| Attribute | Verified V3.0 status |
| :--- | :--- |
| Target operating system | `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `wsl2_live_verified = false`) |
| Regulatory posture | Follows ASME V&V 20 and ASME V&V 40 principles; `asme_vv40_formal_certification = false` |
| External audit and pilot status | `third_party_independent_auditor = false`, `industrial_pilot = false` |
| Sealed V2 test split isolation | `sealed_v2_test_accessed = false` across all V3.0 runs |
| License isolation in core | `0` GPL, LGPL, or AGPL imports across `74` Python files; `gmsh`, `CalculiX`, and `Code_Aster` execute strictly as external subprocesses (`shell=False`) |
| Network and telemetry | Offline runtime, `0` outbound calls, `0` external CDNs, verified `docker build --network=none` and `docker run --network=none` |
| Industrial scope | Energy, industrial mechanics, pressure vessels, offshore structures, and medical devices (automotive and pyrotechnic applications excluded) |

Phases 0, 1, and 2 of V3.0 are closed with one documented statistical reserve on `datacenter` seed `50003` (`5/6` Checkpoint 2c gates PASS, `overall_checkpoint_2_pass = false`). Phase 3 (commercial adapters for Abaqus, LS-DYNA, and Slurm) and Phase 4 (3D Proper Orthogonal Decomposition field reduction) remain frozen until an external pilot specifies requirements.

## V3.0 release results (Phases 0 to 2c)

All four V3.0 verdict JSON files were archived without post-run edits in [demos/07_v3_0_campaign_proxy/](demos/07_v3_0_campaign_proxy/), accompanied by a SHA-256 release manifest (`v3_0_release_sha256.txt`) and an OpenTimestamps proof (`v3_0_release_sha256.txt.ots`, submitted to Bitcoin calendars; Bitcoin block confirmation pending at release publication). Full audit details are in [RELEASE_NOTES_V3_0.md](RELEASE_NOTES_V3_0.md) and [demos/07_v3_0_campaign_proxy/V3_PHASE0_2_VERDICTS.md](demos/07_v3_0_campaign_proxy/V3_PHASE0_2_VERDICTS.md).

### Phase 0: multi-fidelity L0 to L1 cascade on bolted clevis

On the pre-trained 3-body bolted clevis family (`bolted_clevis_v1_service`, `d = 13`), Phase 0 relaxes the lower `log_sn` bound from `-6.0` to `-8.5` and places a parameter-only `L0` ARD GP (30 analytical descriptors, zero meshing, zero FEA) ahead of `L1` (`M1 Code_Aster` linear tie pre-solve plus 24D residual GP). The two stages share the error budget via a union bound (`alpha_L0 = 0.025`, `alpha_L1 = 0.025`, sum `0.05`).

Evaluated by 5-fold cross-validation on `cal_v23` (`n = 239`, `zero_test_200_access = true`, mixed tolerance `max(10%, 10 um)` on `u_max_mm` and `10%` relative on `sigma_p99_bracket_mpa`):

| Metric (`cal_v23`, `n = 239`) | V2.4 baseline (`L1` only) | V3.0 cascade (`L0` to `L1`) | Checkpoint 0 gate |
| :--- | ---: | ---: | :--- |
| Mean `L0` latency | n/a | `1.331 ms` | `< 10 ms` PASS |
| Mean fast-path time `T_fast` | `6.3482 s` | `0.962 s` | `< 1.0 s` PASS |
| Served fraction `f_served` (`L0` / `L1`) | `76.57%` | `86.61%` (`84.52%` / `2.09%`, `202` / `5` / `32` oracle) | `>= 75%` PASS |
| Net campaign speedup `S_campagne` | `3.713x` | `7.465x` | `>= 4.0x` PASS |
| Simultaneous coverage on served cases | `96.17%` | `98.07%` (`S_low 97.80%`, `S_high 98.28%`) | `>= 95%` PASS |
| `L1` calls wasted on `L0` OOD probes | n/a | `0` | `0` PASS |
| Invariant 4 strict invalidation | `100%` | `100%` | `100%` PASS |

Under a stricter `5%` diagnostic tolerance on `cal_v23`, `f_served` drops to `0.0%` (`239/239` routed fail-closed to the oracle).

### Phase 1: solver-agnostic command adapter and crash recovery

`DeckMaterializer` expands `mustache` placeholders, CalculiX `*PARAMETER` blocks, and top-level Code_Aster `.comm` assignments while computing per-run SHA-256 deck digests. `CommandOracleAdapter` executes solvers in isolated temporary directories (`shell=False`, process-group `SIGKILL` on timeout) and logs steps to an atomic JSONL journal.

| Checkpoint 1 test | Solver and mesh | Max relative diff | Errors / Warnings | Crash recovery | Verdict |
| :--- | :--- | ---: | :--- | :--- | :--- |
| Adapter vs native (`bolted_clevis_m1_tie`) | `Code_Aster 18.1` (`BC-NOM`, `BC-VAR`) | `1.25e-12` (4 QoIs) | `0` errors | `1` resumed, `1` corrupted line repaired, `0` duplicates | PASS |
| Adapter vs native (`datacenter_316L_manifold`) | `CalculiX 2.21` | `0.0` (bit-for-bit, 4 QoIs) | `0 / 0` | Temp directories cleaned | PASS |
| Inter-solver guardrail (`SFC2_L2`, 7,574 nodes) | `CalculiX 2.21` vs `Code_Aster 18.1` | `2.07e-7` force, `3.71e-10` `u_max` | `0 / 0` | MED nodal identity `7.11e-15 mm` | PASS |

### Phase 2c: cold-start online campaign proxy and live dual-solver runs

`OnlineCampaignEngine` accelerates parametric sweeps from scratch without prior offline training. It fits `OnlineARDGP` strictly on `D_train`, maintains physical separation `D_train ∩ D_cal = ∅` (blocking active escalations from entering `D_cal`), screens service readiness with a `D_train`-only closed-form leave-one-out (LOO) admissibility gate (`>= 0.65`), and checks ongoing coverage through random audit probes (`p_audit`) backed by a Clopper-Pearson circuit breaker. Any rejected, OOD, or audited query sets `conformal_valid = False`, `lower_95 = None`, and `upper_95 = None` (Invariant 4).

Phase 2c runs a single generic schedule across all families (`rel_tol = 10%`, `alpha = 0.05`, `n_init_cal = 25`, 10 unseen seeds `50000..50009` per campaign). Across Phase 2 dev, 2b, and 2c, seeds draw independent permutations from the same four finite FEA pools (280 to 500 cases); these runs measure Monte Carlo split generalization on finite pools rather than out-of-dataset generalization.

| Campaign | Mode | `N` / `d` | 2c served | 2c pooled coverage (95% CP CI) | 2c net speedup `S_mean` (`S_med`, range) | OOD / Inv4 leaks | 2c status |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | :--- |
| `sfc2` (`force_peak_n`, `peeq_max`) | `BATCH_EXCHANGEABLE` | `280` / `6` | `2,316` | `96.29%` `[95.43, 97.02]` | `5.79x` (`5.76x`, `5.37..6.39x`) | `0 / 0` | PASS |
| `datacenter` Option B (`u_max`, `sigma_p99`, `T_rise`) | `BATCH_EXCHANGEABLE` | `440` / `9` | `3,407` | `96.95%` `[96.31, 97.50]` | `4.87x` (`5.19x`, `2.04..6.57x`) | `0 / 0` | PASS cov / reserve `< 5x` |
| `hip_v2` (`u_max`, `sigma_p99`) | `BATCH_EXCHANGEABLE` | `500` / `10` | `47` | `85.11%` `[71.69, 93.80]` | `1.01x` (`1.00x`, `1.00..1.08x`) | `0 / 0` | FAIL_CLOSED (`LOW_N`) |
| `bolted_clevis` (`u_max_mm`, `sigma_p99_bracket_mpa`) | `BATCH_EXCHANGEABLE` | `500` / `13` | `0` | `None` (`0/0`) | `1.00x` (`1.00x`, `1.00..1.00x`) | `0 / 0` | FAIL_CLOSED |
| `bolted_clevis_mf_m1` (MF diagnostic, `log_ratio`) | `BATCH_EXCHANGEABLE` | `500` / `13` | `0` | `None` (`0/0`) | `0.96x` (`t_coarse = 3,303.9 s`) | `0 / 0` | FAIL_CLOSED (MF) |
| `datacenter_drift_aci` | `SEQUENTIAL_ACI` | `440` / `9` | `3,167` | `98.01%` `[97.46, 98.47]` | `3.61x` (`3.48x`, `2.93..4.37x`) | `0 / 0` | ACI_DIAGNOSTIC |
| `hip_v2_drift_aci` | `SEQUENTIAL_ACI` | `500` / `10` | `918` | `79.85%` `[77.10, 82.40]` | `1.23x` (`1.21x`, `1.07..1.46x`) | `0 / 0` | ACI_DIAGNOSTIC |

Live dual-solver integration ran `N = 60` variants per solver (`d = 3`, crash plus corrupted JSONL line injected at step 50, followed by 10 live spot-checks):

| Live campaign (Phase 2c) | Served / Esc / Audit | Net speedup `S_net` | Errors / Warnings | Crash parity (`sha`/`ord`/`0-dup`) | Live spot-checks | Status |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| `Code_Aster 18.1` (`bolted_clevis_m1_tie`) | `19` / `0` / `2` (`41/41` unique) | `1.46x` | `0 / 0` | `True` / `True` / `True` | `10/10` (`max_rel_err = 1.39%`) | PASS |
| `CalculiX 2.21` (`sfc2_l2`, `OMP=1`) | `20` / `0` / `1` (`40/40` unique) | `1.50x` | `0 / 0` | `True` / `True` / `True` | `10/10` (`max_rel_err = 0.020%`) | PASS |

During Phase 2b live testing, Ubuntu `/usr/bin/ccx 2.21` running its default Spooles direct solver under `OMP_NUM_THREADS=4` produced silent numerical corruptions on `5/30` runs (`16.7%`, up to `+1030%` on `sigma_p99` with `rc == 0`, `0 *ERROR`, and `0 *WARNING`). Enforcing `OMP_NUM_THREADS=1`, `CCX_NPROC_STIFFNESS=1`, and `CCX_NPROC_EQUATION_SOLVER=1` unconditionally inside `CommandOracleAdapter._build_env` eliminated the anomaly (`0/30`).

### Root cause of the single V3.0 reserve (`datacenter`, seed `50003`)

Checkpoint 2c passes 5 of 6 gates (`active_served_coverage_ge_94pct`, `zero_silent_ood_leaks_and_zero_inv4_violations`, `all_batch_d_train_cal_disjoint_and_pure`, `aci_drift_mode_honestly_labeled`, and `live_dual_solver_integration_and_crash_recovery_pass`). The sixth gate (`target_at_least_2_families_ge_5x_pass`) fails by `0.135x` because `datacenter` mean speedup is `4.87x` (`5.19x` median; mean across the other 9 seeds is `5.18x`).

Read-only inspection of seed `50003` (`S = 2.04x`, `99.56%` coverage) traced the drop to a single clean calibration case (`V21-D-CA-0078`, `4.21%` error on `sigma_p99` against `1.03%` predicted `t_std`, `|z| = 4.01`) landing at `cal[1]`. Under exact unrelaxed split-conformal calibration at `alpha = 0.05`, the rank formula `k = ceil((n_cal + 1)(1 - 0.05))` equals `n_cal` whenever `n_cal <= 38`, which locks `q_cal` to the raw sample maximum (`6.54..8.13`) across 10 epochs until accumulated audit probes bring `n_cal` to `42` around step 410 of 440. No post-hoc retuning was applied. For industrial campaigns of `800` to `1,000` variants, starting at `n_init_cal = 39` exits the `k = n_cal` regime from epoch 0 for under `5%` warm-start overhead.

## V2.4 and V2.3 sealed validation foundations

V3.0 builds on sealed V2.4 single-pass evaluations ([demos/06_v2_4_sealed_verdicts/](demos/06_v2_4_sealed_verdicts/)), V2.3 Type A physical validation anchored in Bitcoin mainnet block `981831` ([demos/05_v2_3_trl4_hardened/](demos/05_v2_3_trl4_hardened/)), V2.0 surface-only preregistration anchored in Bitcoin mainnet block `979344` ([demos/05_v2_0_preregistered/](demos/05_v2_0_preregistered/)), and the `v0.3.0` analytical and nonlinear solver suite ([demos/01](demos/01_medical_hip_morse_taper/) to [demos/04](demos/04_blind_validation/)).

| Validation milestone | Physics and oracle | Key verified blind metrics and disclosed limits | Proof directory |
| :--- | :--- | :--- | :--- |
| V2.4 `bolted_clevis_v1_service` (`5/5` PASS) | 3-body S355 + 10.9 contact, `Code_Aster 18.1` / `CalculiX 2.21` | Mixed `max(10%, 10 um)` / `10%` on 200 blind disjoint cases: `f_served = 78.5%` (`157/200`, `3.88x` speedup, up from `37.5%` in V2.3; pure-relative `10%` comparator `25.0%`), simultaneous coverage `97.5%` (`boot_p05 = 95.5%`), `300/300` OOD rejected. | [demos/06_v2_4_sealed_verdicts/](demos/06_v2_4_sealed_verdicts/) |
| V2.4 `hip_v2` (`9/9` PASS) | Ti-6Al-4V `*PLASTIC + NLGEOM`, JAX/Equinox `M = 5` + `CalculiX 2.21` | Local-scale Mondrian conformal on 200 uniform + 64 plastic-boundary cases: `H1 = 97.5%`, global coverage `96.0%`, `Q2 = 96.83%` (`med_rel_hw_u = 6.67%`, `98.41%` served vs `0.0%` in V2.3), `plastic_45` PEEQ recall `96.0%` (`48/50`, `2` FN), elastic FPR `0.0%` (`0/185`), `300/300` OOD rejected. | [demos/06_v2_4_sealed_verdicts/](demos/06_v2_4_sealed_verdicts/) |
| V2.3 / V2.4 SFC2 Ti-6Al-4V physical validation | Type A multi-replicate (`Boyce et al. 2016`, Zenodo MIT `10.5281/zenodo.21251671`), `CalculiX` vs `Code_Aster` | 5 RD calibration bars + 5 blind TD physical coupons over pre-necking `[0.30, 1.00] mm`. Dual-solver `F(u)` parity `0.405%` L2 (`0.010%` on nodal `U`), Roache `GCI_fine = 0.070%`. Both dual FEA and FEA-only `SFCARDGPModel` achieve `1.34%` mean error vs blind TD mean (`10/10` within `U_val_95`, `50/50` OOD invalidated, `2/5` individual coupons covered simultaneously). V2.4 Hill'48 MGIS MFront diagnostic (`0.334%` dual-solver L2 parity) removes yield-onset offset (`-51.05 N` vs `-451.83 N`) but overpredicts post-yield (`+745.21 N`), confirming rolled Ti-6Al-4V requires directional or distortional hardening. | [demos/05_v2_3_trl4_hardened/](demos/05_v2_3_trl4_hardened/), [demos/06_v2_4_sealed_verdicts/](demos/06_v2_4_sealed_verdicts/) |
| V2.0 surface-only operator (`15/16` PASS, `1` FAIL) | 3D surface-only neural operator (`0` upstream `C3D10` meshing) + `CalculiX 2.21` | Frozen on Bitcoin block `979344` (`826` solves, `0` errors, `< 0.46 GiB` VRAM). Cold speedup `61x..75x` medical (`420.5 ms` med.) and `31x..38x` datacenter (`1,012.6 ms` med., above 1 s). Single published FAIL on datacenter split-conformal `p05` (`89.64%` vs `90.00%` floor), resolved in V2.1+. | [demos/05_v2_0_preregistered/](demos/05_v2_0_preregistered/) |
| `v0.3.0` analytical, contact, and industrial `C3D10` suite | Lamé, Robin `erfc`, Timoshenko, 2-body Dual-Mortar contact, J2 Voce plasticity, 2 CAD benchmarks | Exact theory and `CalculiX 2.21` parity `0.000%` to `1.690%` L2 across all 7 cases (`0.29%` on 2-body contact pressure `p_c`; `0.335%` `u` and `0.354%` `PEEQ` on elastoplastic cylinder; `0.018%` `u` on hip stem; `0.570%` `T - T0` on `T6` Robin manifold). | [demos/03_verification_suite/](demos/03_verification_suite/) |

## Local offline verification

Every published SHA-256 digest, OpenTimestamps proof, exported `.inp` / `.k` deck, analytical benchmark, and industrial `C3D10` cross-check runs locally with Python 3 stdlib and `/usr/bin/ccx`:

```bash
# 1. Verify V3.0 and V2.4 manifest digests, OTS proof, and raw verdicts (no solver needed)
python3 scripts/verify_v3_0_public_evidence.py

# 2. Verify all 14 published V2.3 files against the Bitcoin block 981831 OTS manifest (no solver needed)
python3 scripts/verify_v2_3_public_evidence.py

# 3. Verify historical SHA-256 checksums, FEA decks, and V2.0 Bitcoin block 979344 proof (no solver needed)
python3 scripts/verify_benchmarks.py

# 4. Run CalculiX 2.21 live on all 5 analytical and nonlinear verification cases
python3 scripts/verify_analytical_benchmarks.py

# 5. Run live CalculiX 2.21 apple-to-apple cross-check on both industrial C3D10 CADs (< 5% L2 gate)
python3 scripts/crosscheck_ccx.py
```

## Remaining gates for TRL 5

Moving from `TRL 4` to `TRL 5` requires two external milestones that cannot be self-certified:

1. An independent third-party audit on an external industrial pilot geometry and parametric campaign.
2. Live verification on Windows 11 and WSL2 if non-Linux deployment enters scope.

Engineering teams evaluating parametric `Code_Aster` or `CalculiX` campaigns, or requesting the detailed V3.0 scientific and technical reference, can open a technical inquiry via [GitHub Issues](https://github.com/axonphyx/axonphyx/issues).

## Repository layout

```text
.
├── README.md
├── RELEASE_NOTES_V3_0.md
├── RELEASE_NOTES_V2_3.md
├── CHANGELOG.md
├── LICENSE
├── assets/
│   ├── axonphyx-banner.png
│   ├── axonphyx-lockup.png
│   ├── axonphyx-mark.png
│   ├── screenshots/
│   ├── v2_0/
│   └── validation/
├── demos/
│   ├── SHA256SUMS.txt
│   ├── AUDIT_BENCHMARKS.md
│   ├── 01_medical_hip_morse_taper/
│   ├── 02_datacenter_liquid_manifold/
│   ├── 03_verification_suite/
│   ├── 04_blind_validation/
│   ├── 05_v2_0_preregistered/
│   ├── 05_v2_3_trl4_hardened/
│   ├── 06_v2_4_sealed_verdicts/
│   └── 07_v3_0_campaign_proxy/
└── scripts/
    ├── verify_v3_0_public_evidence.py
    ├── verify_v2_3_public_evidence.py
    ├── verify_benchmarks.py
    ├── verify_analytical_benchmarks.py
    └── crosscheck_ccx.py
```
