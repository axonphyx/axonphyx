# 04 — Blind Verification Campaign (`282` CalculiX 2.21 Runs)

This directory contains the sealed raw JSON outputs and split manifests from AXONPHYX's blind numerical verification campaign against `/usr/bin/ccx 2.21` (`275` fresh blind runs + `7` canonical `v0.3.0` checks = **`282` CalculiX 2.21 solves, `0` errors, `0` warnings**).

## Published Sealed Artifacts (Verified in `demos/SHA256SUMS.txt`)

| File | Contents |
| :--- | :--- |
| [`split_manifest_id_datacenter.json`](split_manifest_id_datacenter.json) | Geometry-disjoint SHA-256 split manifest for Family 1 In-Distribution (`D_train = 36`, `D_cal = 55`, `D_test = 60` blind; `151/151` ccx runs OK). |
| [`id_datacenter_results.json`](id_datacenter_results.json) | Per-case pure surrogate (`2.33 ms`) vs. Hybrid AMG direct parity (`N_test = 60`), 95% Split-Conformal empirical coverage (`96.7%` / `98.3%` / `100.0%`, `0` exclusions), and absolute thermal errors (`0.472 K` worst node). |
| [`ood_multiphysics_results.json`](ood_multiphysics_results.json) | OOD detector benchmark (`60` ID vs. `30` OOD → `AUROC = 1.0000`, `FNR = 0.00%`, `FPR = 0.00%`, `30/30` conformal bounds invalidated) + direct GPU physics fallback parity across 6 nonlinear multiphysics sub-cases (`< 3.5%` vs. `ccx 2.21`). |
| [`split_manifest_fewshot_cucrzr.json`](split_manifest_fewshot_cucrzr.json) | Geometry-disjoint SHA-256 split manifest for unseen OOD `CuCrZr` adaptation (`D_pool = 40`, `D_cal_new = 50`, `D_test_ood = 30`; `120/120` ccx runs OK). |
| [`fewshot_lora_results.json`](fewshot_lora_results.json) | 3-seed Few-Shot LoRA adaptation curves (`K = 0..32`, 3 strategies, `~32 KB` isolated adapter), catastrophic forgetting check (`0.000%` isolated vs. `25.35% u / 32.99% ΔT` unisolated), post-adaptation conformal recalibration, and amortized Pareto break-even `N*` (`16.1` vs. SPOOLES 4T, `16.5` vs. 5× fast PaStiX/MUMPS sensitivity). |

## Transparency Notes

- **Pure Neural `R_PDE` vs. Hybrid AMG Polish:** On the blind ID family (`N_test = 60`), pure neural inference (`2.33 ms`) achieves `1.30%` median `L2(u)` and `1.35%` median `L2(ΔT)` (`0.472 K` worst-node error across all 60 cases), while its raw stiffness-amplified weak residual is `R_PDE ≈ 0.30`. Enabling Hybrid AMG equilibrium polishing brings `R_PDE ≤ 9.97 × 10⁻⁴` and worst-case field error below `0.58%`.
- **Amortized Break-Even `N*` Context:** Break-even curves (`N* = 16.1` vs. SPOOLES 4T; `N* = 16.5` vs. 5× fast PaStiX/MUMPS) model the cumulative wall-clock time on the `14,945`-node `C3D10` manifold (`K = 16` FEA solves + `6.64 s` LoRA GPU adaptation + `2.07 ms` pure neural inference). On the lightweight `220`-node parametric conduit (`0.789 s/eval`), break-even is `N* = 24.5` evaluations.
- **Numerical Verification Scope:** All artifacts in this directory represent **automated numerical verification** against `CalculiX 2.21` and exact analytical theory — not experimental physical validation or formal ASME V&V 40 certification.
