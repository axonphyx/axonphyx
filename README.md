![AXONPHYX Banner](assets/axonphyx-banner.png)

# AXONPHYX

**Air-gapped 3D hybrid thermomechanical solver: surface-only 3D neural field operator first, OOD & weak-equilibrium gate (`R_PDE`), and automatic fallback to the reference FEA solver (`CalculiX 2.21` verified in V2.0; `Code_Aster` supported via Week-1 parity in pilot evaluations).**

`V2.0: 15/16 Preregistered Gates PASS (1 Conformal FAIL Published)` · `Cold Speedup (0% Cache): 61×–75× Med / 31×–38× DC` · `826/826 CalculiX 2.21 Solves (0 Errors)` · `Air-Gapped < 0.46 GiB VRAM (FP32)`

This repository separates two clean, verifiable milestones:
1. **AXONPHYX V2.0 (`v2.0.0`, current generation — `demos/05_v2_0_preregistered/`):** Surface-only 3D neural field operator (`0` upstream `C3D10` meshing) paired with OOD guardrails, on-demand weak-residual verification (`R_PDE`), and automatic FEA fallback, evaluated in a single Bitcoin-timestamped pass (`826` `CalculiX 2.21` solves).
2. **Direct GPU FEA & Analytical Parity Foundation (`v0.3.0`, preserved in `demos/01`–`04`):** Closed-form analytical & nonlinear verification suite (Lamé, Robin `erfc`, Timoshenko, 2-body Dual-Mortar contact, J2 Voce elastoplasticity), two industrial `C3D10` CAD cross-checks, and the initial 282-run meshed baseline (`v0.3.0`) used as the pre-surface comparison baseline in V2.0.

---

## 1. V2.0 Hybrid Execution Flow (Neural Network First, FEA Fallback on Doubt)

In `v0.3.0`, neural inference ran in milliseconds once meshed, yet upstream `C3D10` volume meshing consumed over 99% of wall-clock time (`3.9×–6.6×` real end-to-end speedup). **AXONPHYX V2.0** eliminates upstream volume meshing for in-domain screening while keeping the FEA solver authoritative whenever any case drifts:

1. **Stage 1 — 3D Neural Field Operator (Surface-Only):** Extracts the `dim = 2` B-Rep skin, `64` geodesic patches, and `4,096` interior QMC query points (`0` upstream `C3D10` elements, `M = 5` native-FP32 ensemble, `< 0.46 GiB` VRAM on an `8 GiB` Quadro M4000). Runs in **`420.5 ms`** median on the Ti-6Al-4V hip stem and **`1,012.6 ms`** median on the 316L cooling manifold (above `1 s`, therefore not described as sub-second).
2. **Stage 2 — OOD Guardrail & Weak Equilibrium (`R_PDE`):** Screens convex hull, constant-parameter locks, latent/ensemble spread, and—on demand—meshes `C3D10` to compute the unbiased weak residual `R_PDE = ||r_weak||₂ / ||f_ext||₂` (`≤ 0.05` gate).
3. **Stage 3 — Automatic FEA Fallback (`CalculiX 2.21` / `Code_Aster`):** On any OOD trigger, lock breach, or `R_PDE > 0.05`, conformal bounds are explicitly invalidated (`conformal_valid = false`) and the geometry routes to the reference FEA solver (`CalculiX 2.21` across all `826` V2.0 benchmark solves; `Code_Aster` / `Abaqus` supported via Week-1 BC and mesh parity verification in pilot evaluations).

---

## 2. V2.0 Preregistered Scorecard (`15 / 16` PASS, `1 / 16` FAIL — Block `#979344`)

All `66` files (code, checkpoints, calibrators, OOD thresholds, and pass/fail criteria) were SHA-256 frozen in [PREREGISTRATION_V2.json](demos/05_v2_0_preregistered/PREREGISTRATION_V2.json) and anchored on **Bitcoin mainnet block `#979344`** (`2026-12-08T22:22:21Z`, confirmed on `blockstream.info` and `mempool.space`) **prior** to generating disjoint test cases seeded from that block hash. Zero post-hoc tuning or reclassification was applied (`third_party_independent_auditor = false`, local self-sealing):

| Verification Criterion | Target | `v0.3.0` Meshed Baseline | Medical (`Ti-6Al-4V` Hip Stem) | Datacenter (`316L` Manifold) | Verdict (`med` / `dc`) |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Cold Speedup (`0%` cache)** | `≥ 30.0×` vs. 8T `CalculiX` | `3.92×` (`6.54 s`) / `6.64×` (`4.75 s`) | **`60.98×` / `74.96×`** (`420.5 ms` med.) | **`31.14×` / `37.66×`** (`1,012.6 ms` med.*) | **`PASS` / `PASS`** |
| **In-Domain Accuracy (200 unseen)** | `med ≥ 95%`, `dc ≥ 99.5%`, `p95 ≤ 2` | `87.0%` (`σ_p99 89.5%`) / `99.5%` | **`190/200 (95.00%)`** · `σ_p99 98.00%` | **`200/200 (100.00%)`** · `max_cs 0.903` | **`PASS` / `PASS`** |
| **Equal-Budget Gain vs. GP (240 train)** | `med CI95_lo > 0`, `dc` non-reg. | Failed vs. GP (`med`) | **`+6.50 pts`** (`95% CI [+2.50, +10.50]`) | **`+0.50 pts`** (`95% CI [0.00, +1.50]`) | **`PASS` / `PASS`** |
| **Graded OOD Silent Failures (`n = 198`)** | `≤ 1.0%` silent, `FAR ≤ 5%`, `FP = 0` | `7.15% (FAIL)` / `0.61%` | **`1/198 (0.51%)`** · `0/180 (>0)` · `FAR 1.0%` | **`0/198 (0.00%)`** · `FAR 3.5%` | **`PASS` / `PASS`** |
| **95% Split-Conformal (`served_only`)** | `n ≥ 50`, `mean ≥ 93%`, `p05 ≥ 90%` | N/A | `cs 96.97%` · `p05` **`92.42%`** | `cs 94.82%` · `sim 89.64%` · `p05` **`89.64%`** | **`PASS` / `FAIL`** |
| **LoRA Replay (`≥ 50%`) + Rollback** | `0` golden regressions | Golden forgetting | `4 → 0` (rollback rejected `11.78%` ID) | `16 → 0` (rollback rejected `21.09%` ID) | **`PASS` / `PASS`** |
| **Hardware Footprint (`Quadro M4000`)** | Native FP32, `< 5.0 GiB` VRAM | `v0.3.0` footprint | **`0.4362 GiB`** peak VRAM | **`0.4576 GiB`** peak VRAM | **`PASS` / `PASS`** |
| **Solver & Equilibrium (`R_PDE`)** | `0 err/warn`, `5/5` hidden shifts | `v0.3.0` invariants | `413/413` `ccx` `0/0` · `5/5` (linear) | `413/413` `ccx` `0/0` · `5/5` | **`PASS` / `PASS`** |

*\*Datacenter `1,012.6 ms` cold median (`1,152.3 ms` p95) exceeds 1 second and is not described as sub-second. Before the first test case was solved (`0/200`), two Python generator I/O calls were isolated outside the frozen manifest (`66/66` anchored SHA-256 digests intact).*

### V2.0 Visual Evidence (Generated Directly from Frozen Checkpoints)

| Surface-Only Mode (`0` Upstream `C3D10` Meshing) | Predicted 3D `σ_vm` & `ΔT` Fields vs. `CalculiX 2.21` |
| :---: | :---: |
| ![Mode A B-Rep and QMC](assets/v2_0/fig_v2_00_geometries_mode_a_en.png) | ![3D Predicted Fields](assets/v2_0/fig_v2_04_3d_fields_hip_manifold_en.png) |
| **Cold End-to-End Runtime (`0%` Cache)** | **In-Domain Accuracy & Equal-Budget GP Comparison** |
| ![Cold Latency C05](assets/v2_0/fig_v2_01_cold_latency_c05_en.png) | ![H1 and C04_b6 Parity](assets/v2_0/fig_v2_02_h1_c04b6_parity_en.png) |

#### OOD Detection Ablation & Root Cause of the Single `FAIL` (Datacenter Conformal)

On the 316L manifold, direct joint empirical coverage on the `193` served cases is `94.82%`, yet simultaneous all-QoI coverage is `89.64%` and the 200-draw bootstrap 5th percentile lands at **`89.64%`** against the frozen `90.00%` floor (`−0.36 pts`), driven by a `98`-geometry calibration pool and an `89.5%` coverage dip near the OOD edge (quintiles 3–4). The `FAIL` stands unmodified in V2.0; V2.1 remediation expands `n_cal ≥ 200` with distance-stratified conformal quantiles.

![OOD Ablation and Conformal Quintiles](assets/v2_0/fig_v2_03_c11_ablation_and_h5_en.png)

---

## 3. Verify Locally in 60 Seconds (`v2.0.0` + `v0.3.0`)

Every V2.0 cryptographic proof, SHA-256 digest, exported `.inp` / `.k` deck, analytical/nonlinear benchmark, and industrial `C3D10` cross-check can be audited locally using Python 3 stdlib + `/usr/bin/ccx`:

```bash
# 1. Verify all 25 SHA-256 checksums, inspect .inp/.k decks, AND verify V2.0 Bitcoin #979344 proof
python3 scripts/verify_benchmarks.py

# 2. Run CalculiX 2.21 live on all 5 analytical & nonlinear verification cases (v0.3.0 suite)
python3 scripts/verify_analytical_benchmarks.py

# 3. Reproduce the live CalculiX 2.21 apple-to-apple cross-check on both industrial C3D10 CADs (< 5% L2 gate)
python3 scripts/crosscheck_ccx.py
```

---

## 4. Direct GPU FEA & 5-Case Verification Suite (`v0.3.0` Foundation)

The `v0.3.0` direct FEA verification artifacts remain preserved in [demos/01_medical_hip_morse_taper/](demos/01_medical_hip_morse_taper/), [demos/02_datacenter_liquid_manifold/](demos/02_datacenter_liquid_manifold/), [demos/03_verification_suite/](demos/03_verification_suite/), and [demos/04_blind_validation/](demos/04_blind_validation/):

| Benchmark (`scripts/verify_analytical_benchmarks.py` & `scripts/crosscheck_ccx.py`) | AXONPHYX Path | Parity vs. Theory / `CalculiX 2.21` | Status |
| :--- | :--- | :--- | :---: |
| **01 — Thick-Walled Lamé Cylinder** (`C3D8`, `316L`) | Direct 3-level AMG PCG | `0.168%` vs. Lamé · `0.000%` vs. `ccx` | **PASS** |
| **02 — 1D Semi-Infinite Robin `erfc`** (`C3D8`, `316L`, `t = 4.0 s`) | Direct Scalar AMG Euler | `0.430%` on `T − T₀` vs. `erfc` · `0.000%` vs. `ccx` | **PASS** |
| **03 — 3D Cantilever Beam** (`C3D10`, `Ti-6Al-4V`) | Direct 3-level AMG `C3D10` | `1.688%` vs. Timoshenko · `0.000%` vs. `ccx` | **PASS** |
| **04 — 2-Body Frictional Contact** (`C3D8`, `μ = 0.15`, `δ = 0.04 mm`) | Dual-Mortar Augmented Lagrangian | `1.13%` `p_c` vs. Lamé · `0.29%` `p_c` vs. `ccx` | **PASS** |
| **05 — Elastoplastic Thick-Walled Cylinder** (`C3D8`, `*PLASTIC` Voce) | J2 Voce Newton-AMG (`192/192` yielded) | `0.335%` `u`, `0.047%` `σ_vm`, `0.354%` `PEEQ` vs. `ccx` | **PASS** |
| **Industrial 01 — Hip Stem** (`12,304` `C3D10` nodes, ISO 7206-4) | Direct GPU AMG (`R_PDE = 0.0165`) | `0.018%` `\|u\|_max`, `0.077%` `σ_vm (p99)` vs. `ccx` | **PASS** |
| **Industrial 02 — Cooling Manifold** (`14,945` `C3D10` nodes, `T6` Robin) | Direct GPU AMG (`R_PDE = 0.000497`) | `0.570%` `T − T₀`, `1.690%` `\|u\|_max`, `0.669%` `σ_vm` vs. `ccx` | **PASS** |

<details>
<summary><strong>Click to inspect v0.3.0 validation figures and industrial CAD screenshots</strong></summary>

- **Amortized ROI & Break-Even (`N* = 16.1–16.5`):** [assets/validation/fig4_pareto_amortized_compute_time_en.png](assets/validation/fig4_pareto_amortized_compute_time_en.png)
- **In-Distribution Parity (`N_test = 60`):** [assets/validation/fig1_id_calibration_and_parity_en.png](assets/validation/fig1_id_calibration_and_parity_en.png)
- **OOD Separation (`AUROC = 1.0000`) & 6-Regime Fallback Parity:** [assets/validation/fig2_ood_detection_and_multiphysics_parity_en.png](assets/validation/fig2_ood_detection_and_multiphysics_parity_en.png)
- **Few-Shot LoRA Adaptation (`K = 16`, `0.000%` ID Forgetting):** [assets/validation/fig3_fewshot_lora_adaptation_curves_en.png](assets/validation/fig3_fewshot_lora_adaptation_curves_en.png)
- **Hip Stem & Manifold Captures:** `assets/screenshots/demo1_*.jpg`, `assets/screenshots/demo2_*.jpg`

</details>

---

## 5. Honest Scientific Boundaries & Air-Gapped Evaluation

- **Numerical Verification Only:** All reports and datasets in this repository constitute automated **numerical verification** against `CalculiX 2.21` and closed-form analytical theory — **not** formal ASME V&V 40 regulatory certification and include **no experimental physical testing** yet.
- **Monolithic V2.0 Scope & V2.1 Roadmap:** V2.0 surface screening covers monolithic `Ti-6Al-4V` and `316L` geometries; multi-body contact and nonlinear `NLGEOM` `*PLASTIC` weak-residual checks are scoped for V2.1 (while `v0.3.0`'s Dual-Mortar 2-body contact and J2 Voce solvers remain validated in `demos/03_verification_suite/`).
- **Local Self-Sealing:** The V2.0 Bitcoin `#979344` freeze is an internal self-sealed preregistration (`third_party_independent_auditor = false`), published openly so engineering teams can run independent cross-checks.
- **On-Premise Air-Gapped Evaluations:** Bounded **3-week air-gapped pilot evaluations** (Week 1 FEA parity alignment on `CalculiX 2.21` / `Code_Aster` → Week 2 local calibration & OOD/conformal locks → Week 3 frozen blind pass on your parametric `.step` family) are available via [GitHub Issues / Discussions](https://github.com/axonphyx/axonphyx/issues).

---

*This public showcase repository distributes verifiable benchmark decks, sealed output summaries, cryptographic preregistration proofs, numerical audit reports, brand graphics, and read-only verification scripts only. No proprietary solver source code, compiled binaries, or neural model weights are distributed here.*
