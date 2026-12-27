# Changelog

All notable changes to the AXONPHYX public verification showcase are documented in this file.
From `v0.2.0` (`ab5426f`) onward, commit history is strictly linear (no force-pushes) and every milestone is tagged.

<<<<<<< HEAD
## [v2.0.0] — 2026-12-09

### Added
- **AXONPHYX V2.0 Hybrid Architecture (3D Neural Operator First → FEA Fallback):**
  - **Mode A Surface-Only Entry Point:** Extracts `dim = 2` B-Rep skin + `64` geodesic patches + `4,096` interior QMC query points with zero upstream `C3D10` volume meshing (`< 0.44 GiB` medical / `< 0.46 GiB` datacenter native-FP32 VRAM on an `8 GiB` Quadro M4000).
  - **Mode B `R_PDE` & Automatic FEA Fallback:** On-demand `C3D10` weak-residual verification (`R_PDE = ||r_weak||₂ / ||f_ext||₂ ≤ 0.05`) and automatic invalidation/routing to `CalculiX 2.21` (with `Code_Aster` / `Abaqus` supported via Week-1 parity in pilot workflows).
- **Bitcoin Mainnet Preregistered Single-Pass Evaluation (`demos/05_v2_0_preregistered/`):**
  - Froze `66` files via SHA-256 (`PREREGISTRATION_V2.json`, anchored on Bitcoin mainnet block `#979344`, `2026-12-08T22:22:21Z`, verified on `blockstream.info` & `mempool.space`) prior to generating disjoint test cases seeded from the block hash (`796` model cases + `30` live 8-thread `CalculiX 2.21` solves = `826` solves, `0 *ERROR`, `0 *WARNING`).
  - **Verdict (`15/16` PASS, `1/16` FAIL):** `14/14` core gates `PASS` (`60.98×/74.96×` medical `420.5 ms` cold; `31.14×/37.66×` datacenter `1,012.6 ms` cold; `95.00%` medical & `100.00%` datacenter in-domain pass; `+6.50 pts` vs. equal-budget GP; `0.51%` & `0.00%` graded OOD silent failures; `Mode B` `5/5`). Datacenter `H5` split-conformal coverage reported unmodified as **`FAIL`** (`200-draw p05 = 89.64%` vs. `90.00%` floor).
  - Pre-data generator I/O isolation (`AMENDMENT_T4_01`) logged at `0/200` solved cases with `66/66` frozen digests intact; audit posture disclosed as local self-sealing (`third_party_independent_auditor = false`).
- **Updated V2.0 Showcase Assets (`assets/axonphyx-banner.png`, `assets/v2_0/fig_v2_00..04_en.png`):** Replaced top banner with V2.0 hybrid framing and added 3D geometry/field & benchmark figures generated from frozen checkpoints.
=======
## [v2.3.0] - 2026-12-27

Verified maturity scope: **`TRL 4 (hardened + Type A physical validation)`** on `linux_x86_64_airgapped` (`wsl2_scope = out_of_scope_unverified`, `third_party_independent_auditor = false`, `asme_vv40_formal_certification = false`).

### Added
- **V2.3 Public Evidence Bundle (`demos/05_v2_3_trl4_hardened/`, `RELEASE_NOTES_V2_3.md`, `scripts/verify_v2_3_public_evidence.py`):**
  - Published verbatim blind single-pass preregistrations, results, lock files, and pre-freeze calibration records for `hip_v2` and `bolted_clevis_v1_service`, plus the consolidated 51-file SHA-256 manifest (`v2_3_release_sha256.txt`) and confirmed **Bitcoin mainnet block `981831`** OpenTimestamps proof (`v2_3_release_sha256.txt.ots`).
  - **`hip_v2` (Ti-6Al-4V `*PLASTIC + NLGEOM`, JAX/Equinox `M = 5`):** Clean retrain and stratified conformal calibration (`alpha = [0.04, 0.04, 0.025]`) on `test_200`: `H1 = 98.5%` (`197/200`), global coverage `98.0%` (`boot_p05 = 96.5%`), **`Q2 = 100.0%` (`58/58`, `boot_p05 = 100.0%`)**, and `300/300` OOD rejections with conformal invalidation. Raw unadjusted plastic initiation verdict (`tau = 1e-4`) reported transparently: `6/7 = 85.7%` recall (`0.52%` FPR, Clopper-Pearson 95% CI `[42.1%, 99.6%]`; `92.3%` at `0.0%` FPR on `cal_420`).
  - **`bolted_clevis_v1_service` (3-body S355 + 10.9 contact, linear FEA + 24D ARD GP + VDI 2230):** Mixed metrological tolerance `max(10%, 10 um)` on `u_max_mm` and strict `10%` on `sigma_p99_bracket_mpa` passes `4/4` blind gates on `test_200`: `f_served = 37.5%` (`75/200`, `1.497x` net campaign speedup vs. `0.0%` in V2.2), simultaneous coverage `98.49%` (`boot_p05 = 96.98%`), and `300/300` OOD rejections. Discloses raw GP under-dispersion (`q_low = 24.93`, `q_high = 22.32`) and single-pass execution wrapper wiring (`spread_vecs=sigma_gp`).
  - **SFC2 Ti-6Al-4V Type A Multi-Replicate Physical Validation (`Boyce et al. 2016`, Zenodo MIT `10.5281/zenodo.21251671`):** Disjoint `5` RD calibration bars + `5` blind TD physical replicates over pre-necking `[0.30, 1.00] mm`. Layer 1 dual-solver parity (`CalculiX 2.21` vs. `Code_Aster 18.1 GDEF_LOG`): `0.405%` L2 on `F(u)` (`0.010%` L2 on nodal `U`), Roache `GCI_fine = 0.070%`, `1.34%` mean error vs. blind TD mean (`10/10` within `U_val_95`). Layer 2 FEA-only surrogate (`280` runs, zero experimental leakage, `SFCARDGPModel` selected on `val_32`): `1.34%` mean error vs. blind TD mean (`10/10` within `U_val_surr_95`), `2/5` complete individual coupons covered (`74.0%` pointwise, reflecting real RD/TD anisotropy under isotropic J2 plasticity), `50/50` OOD/post-peak probes invalidated, plus explicit `u_input` vs. `s_D` and Roache GCI sensitivity disclosures.
- **Standalone V2.3 Public Evidence Verifier (`scripts/verify_v2_3_public_evidence.py`):** Python 3 stdlib verifier checking all `14/14` published V2.3 files against the Bitcoin-anchored manifest and inspecting the `v2_3_release_sha256.txt.ots` proof for block `981831`.

---
>>>>>>> b79c64d (feat(v2.3): publish TRL 4 (hardened + Type A physical validation) evidence bundle and Bitcoin block 981831 OTS proof)

## [v0.3.0] — 2026-11-28

### Added
- **Live AXONPHYX 5-Benchmark Verification Suite (`demos/03_verification_suite/` + upgraded `scripts/verify_analytical_benchmarks.py`):**
  - Replaced the previous `ccx`-only analytical script with a full 5-case verification suite containing both CalculiX `.inp` decks and live AXONPHYX solver output arrays (`*_axonphyx.json`), verified in Python 3 stdlib + `/usr/bin/ccx`:
    1. **Thick-Walled Lamé Elastic Cylinder (`C3D8`, `316L`)**: AXONPHYX vs. exact plane-strain Lamé **`0.168%` L2**, AXONPHYX vs. `ccx` **`0.000%` L2**.
    2. **1D Semi-Infinite Transient Robin Conduction (`C3D8`, `316L`, `erfc`)**: AXONPHYX vs. Carslaw & Jaeger exact `erfc` **`0.430%` L2** on `T − T₀` (`336.86` vs. `336.94 K`), AXONPHYX vs. `ccx` **`0.000%` L2**.
    3. **3D Cantilever Beam (`C3D10` quadratic, `Ti-6Al-4V`)**: AXONPHYX vs. Timoshenko **`1.688%`**, AXONPHYX vs. `ccx C3D10` **`0.000%` L2**.
    4. **2-Body Non-Conforming Frictional Shrink-Fit Contact (`C3D8`, `μ = 0.15`, `δ_fit = 0.04 mm`, `p_in = 100 MPa`)**: AXONPHYX **3D Dual-Mortar Augmented Lagrangian** contact solver (`p_c = 82.70 MPa`, `R_PDE = 4.04 × 10⁻³`) verified against exact 2-body Lamé (`83.64 MPa`, **`1.13%`**; radial `σ_rr` **`0.47%`**, hoop `σ_θθ` **`2.82%`**) and CalculiX 2.21 `*CONTACT PAIR, TYPE=SURFACE TO SURFACE` (`82.46 MPa`, **`0.29%`** on `p_c`, **`3.42%`** L2 on `u`).
    5. **Elastoplastic Thick-Walled Cylinder (`C3D8`, `316L`, `*PLASTIC` Voce, `p_i = 240 MPa`)**: Exercises real J2 elastoplastic yielding across `192/192` elements (`PEEQ_max = 0.00773`, `σ_vm,max = 308.77 MPa > σ_y0 = 290 MPa`). Verified against CalculiX 2.21 `*PLASTIC`: **`0.335%` L2 on `u`**, **`0.047%` L2 on `σ_vm`**, and **`0.354%` L2 on `PEEQ`** (`0.00773` vs. `0.00770`).
- **Complete CalculiX 2.21 Linear Solver Timing Table (`demos/AUDIT_BENCHMARKS.md`):** Measured wall-clock times across `SPOOLES` (`OMP=1` and `OMP=4`), `ITERATIVE SCALING`, and `ITERATIVE CHOLESKY`, with explicit documentation that Debian/Ubuntu `/usr/bin/ccx 2.21` does not link `PASTIX` or `PARDISO`.
- **Annotated Git Tags (`v0.2.0` on `ab5426f`, `v0.3.0`) and `CHANGELOG.md`:** Permanent versioned audit trail.

### Fixed
- **Elastoplastic Newton Predictor Transition:** Fixed a yield-surface line-search deadlock in AXONPHYX's incremental Newton-AMG elastoplastic solver when starting a force-controlled step directly on the yield surface (`f_trial = 0`, `PEEQ_prev > 0`), reducing Benchmark 05 elastoplastic error from `79.5%` (`R_PDE = 0.35`) to `0.335%` L2 (`R_PDE = 3.89 × 10⁻⁴`).
- **Mode-I Fracture Mechanics Driving Stress (Benchmark 01 — Hip Stem):** Switched NASGRO fatigue driving stress `σ_cyc` from von Mises p99.5 (`132.37 MPa`) to **maximum principal tensile stress `σ_1 = max(0, λ_max(σ_ij))`** at the lateral femoral neck (`x ≥ −70 mm`, 25 mm clear of ISO potting and excluding the head load patch): `σ_cyc = 111.74 MPa` (`FE_NECK_MAX_PRINCIPAL_S1`, element-averaged nodal projection; `ccx` surface extrapolation `132.44 MPa`), yielding `K_I = 4.93 MPa√m`, `ΔK_app = 4.44 MPa√m` vs. `ΔK_th = 2.85 MPa√m`, `da/dN = 8.53 × 10⁻⁷ mm/cycle`.
- **Explicit Solver-Path & Timing Honesty:** Clarified prominently that out-of-domain CAD assemblies execute AXONPHYX's **direct GPU matrix-free AMG physical solver** (not a neural surrogate pass), removed unqualified `9.3× faster` speedup headlines against SPOOLES, and prioritized CalculiX reference `L2` accuracy (`0.011%` on Hip `u`) ahead of internal `R_PDE`.
- **Manifold Analytical Shrink-Fit Delta Explanation (`40.1 → 55.6 MPa`):** Documented the exact closed-form analytical Lamé interference formula `p_c = k_n · (δ_fit + u_r)` (`k_n = 1,442.54 MPa/mm`, cold `p_c = 43.28 MPa`) explaining why enabling coupled thermal expansion (`α = 1.6 × 10⁻⁵ /K`) on the corrected 2-surface `T6` Robin thermal field shifted mean radial displacement on `SHRINK_CONTACT` from `−0.0022 mm` (`40.1 MPa` in `v0.1.0`) to `+0.00854 mm` (`55.6 MPa` from `v0.2.0` onward).

---

## [v0.2.0] (`ab5426f`) — 2026-11-28

> **History Transparency Note:** The repository history prior to `ab5426f` (`v0.1.0`) was rewritten and force-pushed during the initial audit remediation. All defects identified in `v0.1.0` by independent CalculiX 2.21 review are recorded below for permanent traceability. History is strictly append-only from `v0.2.0` (`ab5426f`) onward.

### Fixed (Addressing Independent Audit of `v0.1.0`)
- **CalculiX `.inp` Deck Executability (`EXIT = 201` → `EXIT = 0`):** Exported facial `*SURFACE, TYPE=ELEMENT` sets, standard `C3D10` node ordering (Gmsh-to-CalculiX `(8, 9)` swap), exact `*FILM` faces (`F1..F4`), and `*COUPLED TEMPERATURE-DISPLACEMENT, DIRECT`.
- **Benchmark 01 (Hip Stem) Parity (`38 mm` vs. `0.65 mm` → `0.011%` L2):** Aligned ISO 7206-4 distal potting (`STEM_POTTED_ISO`, 1,356 nodes `x ≤ −95 mm`) and `*CLOAD` resultant (`3,469.7 N`) identically between AXONPHYX and CalculiX; fixed biased `R_PDE` denominator (`||r_weak||_2 / ||f_ext||_2`).
- **Benchmark 02 (Manifold) Thermal Parity (`26.9%` → `0.570%` L2 on `T − T₀`):** Replaced corner-only `T3` Robin integration on `C3D10` with exact 6-point Dunavant quadratic **`T6`** quadrature, aligned both AXONPHYX and `.inp` to the 2 wetted surfaces (`ROBIN_WALL + COOLING_SLEEVE`), and coupled linear thermal expansion (`α = 1.6 × 10⁻⁵ /K`), which also raised the post-processed analytical shrink-fit estimate from `40.1 MPa` to `55.6 MPa`.
- **NASGRO `da/dN` Unit Bug (`1000×`):** Fixed missing `m/cycle → mm/cycle` conversion (`× 1000`) and switched `σ_cyc` from hardcoded `260 MPa` to FE-computed stress.
- **Strict OOD Conformal Discipline & Anti-Overclaim:** Explicitly invalidated all 95% conformal intervals and `SEALED` claims on out-of-domain cases (`INVALIDATED_OOD_NO_GUARANTEE`, `sealed_95pct = False`); removed formal ASME V&V 40 certification wording and unmeasured latency claims; labeled monolithic contact pressures as analytical estimates; replaced inline-dollar MathJax syntax with Unicode/HTML subscripts.

---

## [v0.1.0] — 2026-11-27 *(Superseded by `v0.2.0`)*
- Initial public release of AXONPHYX brand assets, cockpit captures, and two `C3D10` demonstration decks (contained the `ccx` deck syntax, `T3` Robin quadrature, Hip BC/load mismatch, `da/dN` unit, and OOD conformal overclaim defects remediated in `v0.2.0`).
