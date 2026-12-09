# AXONPHYX V2.0 — Preregistered Verification Artifacts (`15/16` PASS, `1` FAIL)

This directory contains the public cryptographic provenance and sealed scorecard outputs for **AXONPHYX V2.0 MVP**, evaluated in a single locked pass against **CalculiX 2.21** (`796` model evaluation cases + `30` live 8-thread timing solves = `826` solves, `0 *ERROR`, `0 *WARNING`).

## Contents
- `PREREGISTRATION_V2.json` — Pre-test SHA-256 manifest freezing `66` files (`root_sha256 = 74cdfb515137b6094f0d79bb18706061e8cdf406aee15d2f532be00418688760`).
- `tranche4_ots_bitcoin_proof.json` — OpenTimestamps attestation anchored in **Bitcoin mainnet block `#979344`** (`2026-12-08T22:22:21Z`, verified independently on `blockstream.info` and `mempool.space`, `all_explorers_match = true`).
- `tranche4_claim_grade_summary.json` — Complete single-pass evaluation metrics across all `16` preregistered gates (`14/14` core gates `PASS`; `1/2` split-conformal `H5` gates `PASS` — `datacenter` `FAIL` at `200-draw p05 = 89.64%` vs. `90.00%` floor, published with zero post-hoc tuning).

## Offline Provenance Check (Python 3 stdlib)

```bash
python3 - <<'PY'
import hashlib, json
from pathlib import Path

d = Path("demos/05_v2_0_preregistered")
prereg_sha = hashlib.sha256((d / "PREREGISTRATION_V2.json").read_bytes()).hexdigest()
ots = json.loads((d / "tranche4_ots_bitcoin_proof.json").read_text())
summary = json.loads((d / "tranche4_claim_grade_summary.json").read_text())

assert prereg_sha == ots["preregistration_file_sha256"], (prereg_sha, ots["preregistration_file_sha256"])
assert ots["status"] == "CONFIRMED_ON_BITCOIN_MAINNET"
assert ots["bitcoin_attestations_verified"][0]["all_explorers_match"] is True
assert summary["provenance"]["n_frozen_files_sha256_verified"] == 66

print(f"OK: PREREGISTRATION_V2.json SHA-256 = {prereg_sha}")
print(f"OK: Bitcoin mainnet block #{ots['canonical_anchor_block_height']} ({ots['canonical_anchor_block_utc']})")
print(f"OK: Public positioning = {summary['provenance']['public_positioning']}")
PY
```

## Disclosures
- **Audit Qualification:** Local internal self-sealing (`third_party_independent_auditor = false`), open to independent third-party cross-checks.
- **Pre-Data Amendment (`AMENDMENT_T4_01`):** At `0/200` solved cases before any test datum existed, two Python worker I/O calls were isolated outside the frozen manifest so all `66/66` Bitcoin-anchored SHA-256 digests remained bit-for-bit intact.
