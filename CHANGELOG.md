# Changelog

All notable changes to the AXONPHYX public verification showcase are documented in this file.
From `v0.2.0` (`ab5426f`) onward, commit history is strictly linear (no force-pushes) and every milestone is tagged.

## [v3.0.0] - 2026-12-30

Verified maturity scope: `TRL 4 (hardened + Type A physical validation)` on `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `third_party_independent_auditor = false`, `asme_vv40_formal_certification = false`, `sealed_v2_test_accessed = false`).

### Added
- V3.0 Public Evidence Bundle (`demos/07_v3_0_campaign_proxy/`, `RELEASE_NOTES_V3_0.md`, `scripts/verify_v3_0_public_evidence.py`):
  - Published the four unretouched V3.0 raw JSON verdict files (`v3_phase0_benchmark.json`, `v3_phase1_parity_validation.json`, `v3_phase2_checkpoint2b_verdicts.json`, `v3_phase2_checkpoint2_verdicts.json`), `V3_PHASE0_2_VERDICTS.md`, consolidated SHA-256 manifest `v3_0_release_sha256.txt`, and OpenTimestamps proof `v3_0_release_sha256.txt.ots` (submitted to Bitcoin calendars, block confirmation pending at release publication).
  - Phase 0 (`bolted_clevis_v1_service`, 5-fold CV on `cal_v23`, `n = 239`): `L0` to `L1` multi-fidelity cascade with union-bound error budget (`0.025 + 0.025 = 0.05`) cuts mean fast-path time from `6.3482 s` to `0.962 s` (`1.331 ms` `L0`), raises `f_served` to `86.61%` and net speedup to `7.465x` at `98.07%` simultaneous coverage (`0` wasted `L1` calls on OOD probes; `0.0%` served under a stricter `5%` diagnostic tolerance).
  - Phase 1 (`CommandOracleAdapter` and `DeckMaterializer`, `shell=False`, `0` GPL imports across `74` files): `1.25e-12` max relative diff vs native `Code_Aster 18.1`, `0.0` bit-for-bit vs native `CalculiX 2.21`, and `2.07e-7` force / `3.71e-10` `u_max` inter-solver parity on `SFC2_L2` (7,574 nodes).
  - Phase 2c (`OnlineCampaignEngine`, CPU-only `0.0 GiB` VRAM, 10 unseen seeds `50000..50009`, `rel_tol = 10%`, `n_init_cal = 25`): `5/6` Checkpoint 2c gates PASS (`sfc2` `96.29%` cov at `5.79x`; `datacenter` Option B `96.95%` cov at `4.87x` mean / `5.19x` median with single documented reserve on seed `50003`; `hip_v2` and `bolted_clevis` fail-closed at `0%` to `0.94%` served; `0` OOD leaks and `0` Invariant 4 violations across 72 runs; live dual-solver crash recovery `10/10` on both `Code_Aster 18.1` and single-thread `CalculiX 2.21`).
  - Mitigated Ubuntu `/usr/bin/ccx 2.21` Spooles multi-thread silent corruption (`5/30` runs under `OMP_NUM_THREADS=4` corrupted up to `+1030%` on `sigma_p99` with `rc == 0`) by enforcing `OMP_NUM_THREADS=1`, `CCX_NPROC_STIFFNESS=1`, and `CCX_NPROC_EQUATION_SOLVER=1` (`0/30` anomalies).
- V2.4 Sealed Single-Pass Evidence Bundle (`demos/06_v2_4_sealed_verdicts/`):
  - Published `PREREGISTRATION_V2_4.json`, `V2_4_PHASE2_VERDICTS.md`, blind single-pass locks and results for `bolted_clevis_v1_service` (`5/5` PASS, `f_served = 78.5%`, `3.88x`, `97.5%` cov) and `hip_v2` (`9/9` PASS, `H1 = 97.5%`, `Q2 = 96.83%`, `98.41%` served, `plastic_45` PEEQ recall `96.0%`, `0.0%` elastic FPR), plus the SFC2 Hill'48 MGIS MFront parity diagnostic (`0.334%` dual-solver L2 parity).
- Updated `assets/axonphyx-banner.png` to the V3.0 Swiss-editorial brand banner and switched `README.md` top header to `assets/axonphyx-lockup.png`.

### Fixed
- Resolved Git merge conflict markers left in `README.md` and `CHANGELOG.md` from the `v2.3.0` commit.

---

## [v2.3.0] - 2026-12-27

Verified maturity scope: `TRL 4 (hardened + Type A physical validation)` on `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `third_party_independent_auditor = false`, `asme_vv40_formal_certification = false`).

### Added
- V2.3 Public Evidence Bundle (`demos/05_v2_3_trl4_hardened/`, `RELEASE_NOTES_V2_3.md`, `scripts/verify_v2_3_public_evidence.py`):
  - Published verbatim blind single-pass preregistrations, results, lock files, and pre-freeze calibration records for `hip_v2` and `bolted_clevis_v1_service`, plus the consolidated 51-file SHA-256 manifest (`v2_3_release_sha256.txt`) and confirmed Bitcoin mainnet block `981831` OpenTimestamps proof (`v2_3_release_sha256.txt.ots`).
  - `hip_v2` (Ti-6Al-4V `*PLASTIC + NLGEOM`, JAX/Equinox `M = 5`): clean retrain and stratified conformal calibration on `test_200` reached `H1 = 98.5%` (`197/200`), global coverage `98.0%` (`boot_p05 = 96.5%`), `Q2 = 100.0%` (`58/58`, `boot_p05 = 100.0%`), `300/300` OOD rejections, and raw unadjusted plastic initiation recall `6/7 = 85.7%` (`0.52%` FPR).
  - `bolted_clevis_v1_service` (3-body S355 + 10.9 contact, linear FEA + 24D ARD GP + VDI 2230): mixed metrological tolerance `max(10%, 10 um)` on `u_max_mm` and `10%` on `sigma_p99_bracket_mpa` passed `4/4` blind gates on `test_200` (`f_served = 37.5%`, `1.497x`, simultaneous coverage `98.49%`, `300/300` OOD rejections).
  - SFC2 Ti-6Al-4V Type A Multi-Replicate Physical Validation (`Boyce et al. 2016`, Zenodo MIT `10.5281/zenodo.21251671`): 5 RD calibration bars + 5 blind TD replicates over pre-necking `[0.30, 1.00] mm`. Dual-solver `F(u)` parity `0.405%` L2 (`0.010%` on nodal `U`), Roache `GCI_fine = 0.070%`, `1.34%` mean error vs blind TD mean (`10/10` within `U_val_95` and `U_val_surr_95`, `2/5` individual coupons simultaneously covered, `50/50` OOD/post-peak probes invalidated).
- Standalone V2.3 Public Evidence Verifier (`scripts/verify_v2_3_public_evidence.py`): Python 3 stdlib verifier checking all `14/14` published V2.3 files against the Bitcoin-anchored manifest and inspecting `v2_3_release_sha256.txt.ots` for block `981831`.

---

## [v2.0.0] - 2026-12-09

### Added
- AXONPHYX V2.0 Hybrid Architecture (3D surface-only neural operator first, FEA fallback on doubt):
  - Mode A surface-only entry point extracts `dim = 2` B-Rep skin, `64` geodesic patches, and `4,096` interior QMC query points with zero upstream `C3D10` volume meshing (`< 0.44 GiB` medical / `< 0.46 GiB` datacenter native-FP32 VRAM on an `8 GiB` Quadro M4000).
  - Mode B on-demand `C3D10` weak-residual verification (`R_PDE = ||r_weak||₂ / ||f_ext||₂ <= 0.05`) and automatic invalidation and routing to `CalculiX 2.21`.
- Bitcoin Mainnet Preregistered Single-Pass Evaluation (`demos/05_v2_0_preregistered/`):
  - Froze `66` files via SHA-256 (`PREREGISTRATION_V2.json`, anchored on Bitcoin mainnet block `#979344`, `2026-12-08T22:22:21Z`) prior to generating disjoint test cases seeded from the block hash (`826` `CalculiX 2.21` solves, `0 *ERROR`, `0 *WARNING`).
  - Verdict `15/16` PASS, `1/16` FAIL (`60.98x/74.96x` medical `420.5 ms` cold; `31.14x/37.66x` datacenter `1,012.6 ms` cold; `95.00%` medical and `100.00%` datacenter in-domain pass; `+6.50 pts` vs equal-budget GP; `0.51%` and `0.00%` graded OOD silent failures; datacenter `H5` split-conformal `p05 = 89.64%` vs `90.00%` floor reported unmodified as FAIL).
- Added V2.0 figures (`assets/v2_0/fig_v2_00..04_en.png`) generated from frozen checkpoints.

---

## [v0.3.0] - 2026-11-28

### Added
- Live AXONPHYX 5-Benchmark Verification Suite (`demos/03_verification_suite/` + upgraded `scripts/verify_analytical_benchmarks.py`):
  1. Thick-Walled Lamé Elastic Cylinder (`C3D8`, `316L`): `0.168%` L2 vs exact plane-strain Lamé, `0.000%` L2 vs `ccx`.
  2. 1D Semi-Infinite Transient Robin Conduction (`C3D8`, `316L`, `erfc`): `0.430%` L2 on `T - T0` vs Carslaw & Jaeger `erfc`, `0.000%` L2 vs `ccx`.
  3. 3D Cantilever Beam (`C3D10`, `Ti-6Al-4V`): `1.688%` vs Timoshenko, `0.000%` L2 vs `ccx C3D10`.
  4. 2-Body Non-Conforming Frictional Shrink-Fit Contact (`C3D8`, `mu = 0.15`, `delta_fit = 0.04 mm`, `p_in = 100 MPa`): Dual-Mortar Augmented Lagrangian contact solver (`p_c = 82.70 MPa`, `R_PDE = 4.04e-3`) verified against exact 2-body Lamé (`1.13%`) and CalculiX 2.21 `*CONTACT PAIR` (`0.29%` on `p_c`, `3.42%` L2 on `u`).
  5. Elastoplastic Thick-Walled Cylinder (`C3D8`, `316L`, `*PLASTIC` Voce, `p_i = 240 MPa`): `192/192` yielded elements verified against CalculiX 2.21 `*PLASTIC` (`0.335%` L2 on `u`, `0.047%` L2 on `sigma_vm`, `0.354%` L2 on `PEEQ`).
- Complete CalculiX 2.21 linear solver timing table (`demos/AUDIT_BENCHMARKS.md`) and annotated Git tags (`v0.2.0`, `v0.3.0`).

### Fixed
- Fixed elastoplastic yield-surface line-search deadlock in Newton-AMG, reducing Benchmark 05 error from `79.5%` to `0.335%` L2.
- Switched NASGRO fatigue driving stress `sigma_cyc` on Benchmark 01 (Hip Stem) from von Mises p99.5 (`132.37 MPa`) to maximum principal tensile stress `sigma_1` at the lateral femoral neck (`111.74 MPa`).
- Documented the exact analytical Lamé shrink-fit formula explaining the manifold shift from `40.1 MPa` (`v0.1.0`) to `55.6 MPa` (`v0.2.0+`).

---

## [v0.2.0] (`ab5426f`) - 2026-11-28

Repository history prior to `ab5426f` (`v0.1.0`) was rewritten and force-pushed during the initial audit remediation. History is strictly append-only from `v0.2.0` (`ab5426f`) onward.

### Fixed (Addressing Independent Audit of `v0.1.0`)
- Fixed CalculiX `.inp` deck executability (`EXIT = 201` to `EXIT = 0`), standard `C3D10` node ordering (`(8, 9)` swap), `*FILM` faces, and `*COUPLED TEMPERATURE-DISPLACEMENT, DIRECT`.
- Aligned Hip Stem ISO 7206-4 distal potting and `*CLOAD` resultant (`0.011%` L2 vs `ccx`) and fixed unbiased `R_PDE = ||r_weak||_2 / ||f_ext||_2`.
- Replaced `T3` Robin integration on `C3D10` with exact 6-point Dunavant `T6` quadrature (`26.9%` to `0.570%` L2 on `T - T0`).
- Fixed NASGRO `da/dN` `m/cycle` to `mm/cycle` conversion (`1000x`), enforced strict OOD conformal invalidation, and removed dollar LaTeX syntax from public Markdown.

---

## [v0.1.0] - 2026-11-27 *(Superseded by `v0.2.0`)*
- Initial public release of AXONPHYX brand assets, cockpit captures, and two `C3D10` demonstration decks.
