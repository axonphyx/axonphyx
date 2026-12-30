# AXONPHYX V3.0 (Phases 0 à 2c) : verdicts bruts et clôture

Branche : `v3/campaign-proxy` (ouverte depuis `axonphyx-v2.4-closed`, commit `0e4bffc`).
État algorithmique gelé : `883e52b555dfe95e478c72a7b90faa434bbffe8c` (`883e52b`), tag cible `axonphyx-v3.0-campaign-proxy`.
Statut : Phases 0, 1 et 2 clôturées avec une réserve unique documentée sur le seed `50003` de `datacenter` (`overall_checkpoint_2_pass = false`, 5 gates sur 6 en PASS). Les Phases 3 et 4 restent gelées.

Gouvernance et mentions obligatoires : `asme_vv40_formal_certification = false`, `sealed_v2_test_accessed = false`. Les campagnes statistiques de la Phase 2 rééchantillonnent des permutations indépendantes sur les mêmes quatre bases éléments finis (280 à 500 cas) entre les splits dev (`30000..30009`), 2b (`40000..40009`) et 2c (`50000..50009`), ce qui mesure la généralisation Monte Carlo sur base finie et non une généralisation hors base.

## 1. Empreintes SHA-256 des quatre JSON bruts archivés

Aucun fichier JSON brut n'a été retouché après exécution.

| Phase | Fichier source | Schéma | Empreinte SHA-256 |
|---|---|---|---|
| Phase 0 | `results/v3_phase0_benchmark.json` | `axonphyx.v3.phase0_benchmark.v1` | `62dc23ae2714bcea00e63ef63643e3fa0fd4d1aac18515ebf432cac283733ff9` |
| Phase 1 | `results/v3_phase1_parity_validation.json` | `axonphyx.v3.phase1_parity_validation.v1` | `1e479b4b09c66709fdaa321a97dc239e0df54c7e8dc5d2b1aaa8ec29eb1a079b` |
| Phase 2b (archive) | `results/v3_phase2_checkpoint2b_verdicts.json` | `axonphyx.v3.phase2_checkpoint2b_verdicts.v1` | `75eb9623c101b5e0c389772b350f46d59ff4f9660cac82343c45409842115b06` |
| Phase 2c (clôture) | `results/v3_phase2_checkpoint2_verdicts.json` | `axonphyx.v3.phase2.checkpoint2c_verdicts.v1` | `cb2d8972bed3d38ac60a93232d3af69185990a396add4fa1a6c0bcc68eca09c3` |

## 2. Phase 0 : borne `log_sn` et cascade multi-fidélité `L0` vers `L1`

Source : `results/v3_phase0_benchmark.json` (`zero_test_200_access = true`, `wall_time_s = 243,42 s`).

La borne inférieure `log_sn` sur `bolted_clevis_service_gp.py` passe de `-6,0` (défaut V2.3 préservé pour zéro régression) à `-8,5`, ce qui déplace `log_sn` estimé sur `u_max_mm` de `-6,0` à `-8,2006` (`sigma_p99_bracket_mpa` passe de `-4,2125` à `-4,2121`). En validation croisée 4 plis sur `val_64`, `z_p68` vaut `1,0873` sur `u_max_mm` et `0,9946` sur `sigma_p99_bracket_mpa`, dans l'intervalle `[0,90 ; 1,10]`.

Sur la validation croisée 5 plis de `cal_v23` (`n = 239`, partage de budget `alpha_L0 = 0,025`, `alpha_L1 = 0,025`, borne d'union `0,05`), la cascade `L0` (GP sur paramètres seuls) vers `L1` (`M1 Code_Aster`) réduit le temps rapide moyen `T_fast` de `6,3482 s` à `0,962 s` :

| Indicateur (`cal_v23`, `n = 239`) | Base V2.4 (`L1` seul) | Cascade V3 (`L0` vers `L1`) | Gate Checkpoint 0 |
|---|---:|---:|---|
| Latence moyenne `L0` | n/a | `1,331 ms` | `< 10 ms` PASS |
| Temps rapide moyen `T_fast` | `6,3482 s` | `0,962 s` | `< 1,0 s` PASS |
| Fraction servie `f_served` (`L0` / `L1`) | `76,57 %` | `86,61 %` (`84,52 %` / `2,09 %`) | `>= 75 %` PASS |
| Accélération nette `S_campagne` | `3,713x` | `7,465x` | `>= 4,0x` PASS |
| Couverture simultanée sur servis | `96,17 %` | `98,07 %` (`S_low` `97,80 %`, `S_high` `98,28 %`) | `>= 95 %` PASS |
| Appels `L1` sur sondes OOD `L0` | n/a | `0` | `0` PASS |
| Invariant 4 (invalidation stricte) | `100 %` | `100 %` | `100 %` PASS |

## 3. Phase 1 : couche oracle agnostique (`CommandOracleAdapter`)

Source : `results/v3_phase1_parity_validation.json` (`wall_time_s = 60,55 s`, `shell=False`, zéro import GPL/LGPL dans `src/axonphyx/`).

| Validation Checkpoint 1 | Solveur / Maillage | Écart relatif max | Erreurs / Warnings | Reprise crash | Verdict |
|---|---|---:|---|---|---|
| Adaptateur vs natif (`bolted_clevis_m1_tie`) | `Code_Aster 18.1` | `1,25e-12` (`BC-NOM`, `BC-VAR`) | `0` err | `1` repris, `1` ligne réparée, `0` doublon | PASS |
| Adaptateur vs natif (`datacenter_316L_manifold`) | `CalculiX 2.21` | `0,0` (bit à bit sur 4 QoI) | `0` err / `0` warn | répertoires temp nettoyés | PASS |
| Garde-fou inter-solveurs (`SFC2_L2`, 7574 nœuds) | `CalculiX` vs `Code_Aster` | `2,07e-7` force, `3,71e-10` `u_max` | `0` err / `0` warn | identité MED `7,11e-15 mm` | PASS |

## 4. Phase 2b (archive comparative) et Phase 2c (verdicts de clôture)

Les deux campagnes utilisent un planning générique unique fonction de `(d, N, mode)` avec `rel_tol = 0,10`, `p_audit = 0,03` en `BATCH_EXCHANGEABLE` et `0,05` en `SEQUENTIAL_ACI`, shrinkage OAS sur Mahalanobis, et le jeu `datacenter` Option B (`240` cas `index_cal.json` V2.1 + `200` cas CalculiX V3 générés dans `cache/v3_phase2/datacenter_v3_200/index.json` avec `0` erreur, `0` warning, `0` recouvrement ID/hash et zéro lecture de `cache/v2_1_p0_test_disjoint/`).

La Phase 2b (`40000..40009`, `n_init_cal = 20`, Serve-Gate sur `D_cal >= 0,20`, `CalculiX` live sous `OMP_NUM_THREADS=4`) a mis en évidence deux défauts résolus en Phase 2c (`50000..50009`, `n_init_cal = 25`, LOO Conformal Admissibility Gate `D_train`-only `>= 0,65` en échelle quadrature `sqrt(t_std² + floor²)`, `CalculiX` mono-thread `OMP_NUM_THREADS=1` par défaut).

### 4.1 Volet A (cold-start pur, 10 seeds disjoints par phase) et Volet A-MF

| Campagne | Mode | `N` / `d` | 2b (`40000..40009`) cov / `S_mean` | 2c (`50000..50009`) `n_srv` | 2c cov (IC95 CP) | 2c `S_mean` (`S_med`, min..max) | 2c Inv4 / OOD | Statut 2c |
|---|---|---:|---|---:|---|---|---:|---|
| `sfc2` | `BATCH_EXCHANGEABLE` | `280` / `6` | `95,90 %` / `6,2133x` | `2316` | `96,29 %` `[95,43 ; 97,02]` | `5,7923x` (`5,7623x`, `5,37..6,39x`) | `0 / 0` | PASS |
| `datacenter` (Option B) | `BATCH_EXCHANGEABLE` | `440` / `9` | `94,87 %` / `5,6327x` | `3407` | `96,95 %` `[96,31 ; 97,50]` | `4,8652x` (`5,1893x`, `2,04..6,57x`) | `0 / 0` | PASS cov / réserve 5x |
| `hip_v2` | `BATCH_EXCHANGEABLE` | `500` / `10` | `90,56 %` (`413` srv, FAIL) | `47` | `85,11 %` `[71,69 ; 93,80]` | `1,0095x` (`0,9999x`, `1,00..1,08x`) | `0 / 0` | FAIL_CLOSED (`LOW_N`) |
| `bolted_clevis` | `BATCH_EXCHANGEABLE` | `500` / `13` | `0` srv / `0,9999x` | `0` | `None` (`0/0`) | `0,9999x` (`0,9999x`, `1,00..1,00x`) | `0 / 0` | FAIL_CLOSED |
| `datacenter_drift_aci` | `SEQUENTIAL_ACI` | `440` / `9` | `98,39 %` / `3,7700x` | `3167` | `98,01 %` `[97,46 ; 98,47]` | `3,6085x` (`3,4776x`, `2,93..4,37x`) | `0 / 0` | ACI_DIAGNOSTIC |
| `hip_v2_drift_aci` | `SEQUENTIAL_ACI` | `500` / `10` | `77,68 %` / `1,3109x` | `918` | `79,85 %` `[77,10 ; 82,40]` | `1,2299x` (`1,2136x`, `1,07..1,46x`) | `0 / 0` | ACI_DIAGNOSTIC |
| `bolted_clevis_mf_m1` (MF) | `BATCH_EXCHANGEABLE` | `500` / `13` | `0` srv / `0,9638x` | `0` | `None` (`0/0`) | `0,9638x` (`t_coarse=3303,9s`) | `0 / 0` | FAIL_CLOSED (MF) |

Le seuil unifié d'inclusion au gate de couverture `>= 94 %` est `n_served_total >= 50`, avec publication systématique de la couverture brute et de l'intervalle Clopper-Pearson 95 % pour toute famille servant entre `1` et `49` cas (`hip_v2` : `40/47 = 85,11 %`, IC95 `[71,69 % ; 93,80 %]`, soit `0,94 %` des `5000` requêtes). Sur l'ensemble des 72 exécutions de la Phase 2c (70 Volet A/A-MF et 2 Volet B live), les sondes hors boîte relèvent `0` fuite OOD silencieuse, `0` défaut de détection (`escalation_reason == "OOD"` vérifié) et `0` violation de l'Invariant 4.

### 4.2 Volet B (intégration live dual-solver `CommandOracleAdapter`, `shell=False`)

En Phase 2b, `CalculiX 2.21` sous `OMP_NUM_THREADS=4` a subi des corruptions numériques silencieuses du solveur Spooles multi-thread (`5/30` runs altérés jusqu'à `+1030 %` sur `sigma_p99` avec `rc == 0`, `0 *ERROR`, `0 *WARNING`), conduisant le gouverneur conformel à gonfler `q` (`23,79..36,55`) et à escalader les `24` cas post-warmstart. Le passage à `OMP_NUM_THREADS=1`, `CCX_NPROC_STIFFNESS=1` et `CCX_NPROC_EQUATION_SOLVER=1` (appliqué inconditionnellement avant `env_overrides` dans `CommandOracleAdapter._build_env`) supprime ces anomalies (`0/30` sur essai contrôlé).

En Phase 2c (campagnes symétriques `N = 60`, crash injecté et réparé à l'étape 50, `10` spot-checks live étiquetés `live_smoke_consistency_check` avec critère `>= 9/10`, `p_binom >= 0,05` à `p0 = 0,95`, `max_rel_err <= 10 %`, `0` erreur et `0` warning) :

| Solveur / Famille (Phase 2c) | `N` / Reprise | Servis / Esc / Audit | `S_net` | Err / Warn | Parité crash (`sha`/`ord`/`0-dup`) | Spot-checks live (`live_smoke_consistency_check`) | Statut |
|---|---|---|---:|---|---|---|---|
| `Code_Aster 18.1` (`bolted_clevis_m1_tie`) | `60` / `50` (`1` réparée) | `19` / `0` / `2` (`41/41` uniques) | `1,4621x` | `0 / 0` | `True` / `True` / `True` | `10/10` (`p = 1,0`, `max_rel_err = 1,39 %`, `0/0` err/warn) | PASS |
| `CalculiX 2.21` (`sfc2_l2`, `OMP=1`) | `60` / `50` (`1` réparée) | `20` / `0` / `1` (`40/40` uniques) | `1,4978x` | `0 / 0` | `True` / `True` / `True` | `10/10` (`p = 1,0`, `max_rel_err = 0,020 %`, `0/0` err/warn) | PASS |

### 4.3 Synthèse des 6 gates Checkpoint 2c

| Gate Checkpoint 2c | Verdict 2b | Verdict 2c | Commentaire |
|---|---|---|---|
| `active_served_coverage_ge_94pct` | `false` | `true` | `sfc2` `96,29 %`, `datacenter` `96,95 %` |
| `target_at_least_2_families_ge_5x_pass` | `true` (`2/2`) | `false` (`1/2`) | `sfc2` `5,7923x` PASS ; `datacenter` `4,8652x` (`-0,135x` sous `5,0x`) |
| `zero_silent_ood_leaks_and_zero_inv4_violations` | `true` | `true` | `0` sur 72 runs (assertion `escalation_reason == "OOD"`) |
| `all_batch_d_train_cal_disjoint_and_pure` | `true` | `true` | `D_train ∩ D_cal = ∅` et provenances `WARM_START_CAL`/`AUDIT_PROBE` |
| `aci_drift_mode_honestly_labeled` | `true` | `true` | `ONLINE_ACI_LONG_RUN`, `finite_exchangeable_guarantee = false`, 20/20 runs |
| `live_dual_solver_integration_and_crash_recovery_pass` | `false` | `true` | `Code_Aster` `10/10` et `CalculiX` `10/10` |
| `overall_checkpoint_2_pass` | `false` | `false` | Réserve unique assumée sur le seed `50003` de `datacenter` |

## 5. Analyse de la réserve unique Checkpoint 2c (`datacenter`, seed `50003`)

Sur les 10 seeds disjoints `50000..50009` de `datacenter`, la couverture agrégée atteint `96,95 %` (`3303/3407`, IC95 `[96,31 % ; 97,50 %]`) et la médiane d'accélération atteint `5,1893x` (`5/10` seeds entre `5,39x` et `6,57x`, plus `50006` à `4,9894x`). La moyenne passe à `4,8652x` sous l'effet du seul seed `50003` (`S = 2,0438x`, `225` cas servis ; la moyenne des 9 autres seeds est `5,1787x` à `96,76 %` de couverture).

L'autopsie en lecture seule du seed `50003` établit les faits suivants :

1. Le LOO Serve-Gate est resté ouvert sur les 18 époques (`n_serve_gate_closed_steps = 0`, `train_loo_admissible_frac` entre `0,84` et `1,00`). Les 153 escalades post-warmstart sont toutes des `TOLERANCE_EXCEEDED` (`t_escalated = 7319,55 s` sur `10344,03 s`).
2. La précision du GP est normale : erreur médiane réelle de `1,17 %` sur `sigma_p99`, `0,66 %` sur `u_max` et `0,11 %` sur `T_rise`, avec une couverture empirique de `99,56 %` (`224/225`).
3. Le cas `V21-D-CA-0078` (issu de `cache/v2_1_p0/datacenter/index_cal.json`, `0` erreur, `0` warning) est tiré en position `cal[1]` de `D_cal`. Évalué contre un GP entraîné sur les 439 autres cas, ses erreurs réelles sont `u_max = 0,27 %`, `T_rise = 0,04 %` et `sigma_p99 = 4,21 %` pour un `t_std = 1,03 %` (`|z| = 4,01`, bruit de remaillage 3D en queue de distribution).
4. Dès l'époque 7 (`n_train = 57`, `n_cal = 26`), son score non-conforme atteint `8,126` alors que les 2e et 3e scores de `D_cal` restent entre `3,10` et `3,89`.
5. Tant que `n_cal <= 38`, la formule split-conformal exacte sans relâchement donne `k = ⌈(n_cal + 1)(1 - 0,05)⌉ = n_cal`, soit le maximum brut de `D_cal`. Le quantile `q_cal` reste verrouillé entre `6,54` et `8,13` pendant 10 époques (`n_cal = 26..38`), portant la demi-largeur médiane de `sigma_p99` à `8,33 %` et provoquant les 153 escalades `TOLERANCE_EXCEEDED`.
6. À l'époque 17, quand les sondes d'audit portent `n_cal` à `42` (`>= 39`), le rang passe à `k = 41 < 42`, ce qui éjecte `V21-D-CA-0078` du quantile (`q_cal` redescend de `7,15` à `5,17`, `cal_admissible_frac` remonte de `65,8 %` à `90,5 %`), vers l'étape 410 sur 440.

Aucune correction post-hoc n'est appliquée sur ce mécanisme : augmenter `n_init_cal` à `39` sur des campagnes courtes (`N = 280..440`) a déjà été réfuté par ablation (`datacenter` vers `4,25x`, `sfc2` vers `4,46x`), revenir à `n_init_cal = 20` après observation de `50003` constituerait un réglage post-hoc tout en restant dans le régime `k = n_cal`, et écrêter `D_cal` briserait la garantie conformelle exacte à échantillon fini.

## 6. Domaine validé V3.0 et règles de dimensionnement V3.1

Domaine validé sur `axonphyx-v3.0-campaign-proxy` (`883e52b`) :

- Campagnes paramétriques lisses à maillage fixe ou faiblement bruité (`d <= 9`, `rel_tol = 10 %`) : accélération cold-start nette amortie de `5` à `6x` (`sfc2` `5,79x` à `96,29 %`, `datacenter` Option B `4,87x` moyen / `5,19x` médian à `96,95 %`) avec séparation physique stricte `D_train ∩ D_cal = ∅`, zéro fuite OOD et zéro violation Invariant 4.
- Familles complexes à forte dimension ou remaillage indépendant (`d >= 10`, `hip_v2`, `bolted_clevis` contact unilatéral et diagnostic MF `bolted_clevis_mf_m1` à tolérance relative pure `10 %`) : bascule fail-closed garantie par le LOO Conformal Admissibility Gate `D_train`-only (`0 %` à `0,94 %` servi, `0` violation Invariant 4, `0` fuite OOD).
- Orchestration multi-solveurs sans import GPL (`shell=False`, reprise sur crash atomique par journal JSONL + parité SHA-256 vérifiée) sur `Code_Aster 18.1` et `CalculiX 2.21`.
- Garde-fou déterminisme `CalculiX 2.21` : forçage inconditionnel de `OMP_NUM_THREADS=1`, `CCX_NPROC_STIFFNESS=1` et `CCX_NPROC_EQUATION_SOLVER=1` avant `env_overrides` dans `CommandOracleAdapter._build_env` pour éliminer les corruptions silencieuses du solveur Spooles multi-thread.

Points actés pour V3.1 (hors périmètre V3.0, non modifiés sur `883e52b`) :

- Règle de dimensionnement pour campagnes industrielles longues (`N >= 800..1000`) : démarrer à `n_init_cal = 39` (ou relever temporairement `p_audit` jusqu'à `n_cal = 39`) pour sortir immédiatement du régime `k = n_cal` pour un surcoût fixe inférieur à `5 %`.
- Aligner les `env_overrides={"OMP_NUM_THREADS": "4"}` résiduels de `scripts/v3_phase1_parity_validation.py` sur `"1"`.
- Hygiène différée recensée par la revue finale de branche : sauter le refit périodique dans `OnlineCampaignEngine._finish_escalated_step` une fois `circuit_breaker_tripped` activé, ajouter un contrôle de finitude `parse_float` dans `journal.py`, et unifier les constantes de troncature logarithmique (`-30/+30` vs `-35/+35`) dans `online_conformal.py`.
