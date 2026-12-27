#!/usr/bin/env python3
"""Read-only stdlib verifier for AXONPHYX V2.3 public evidence and OTS proof.

Verifies that every published V2.3 document and sealed JSON artifact matches its
exact SHA-256 entry in demos/05_v2_3_trl4_hardened/v2_3_release_sha256.txt,
checks the Bitcoin mainnet block 981831 OpenTimestamps proof header and digest,
and prints the headline metrics read directly from the sealed JSON files.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

OTS_MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
BTC_ATTESTATION_TAG = bytes.fromhex("0588960d73d71901")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_manifest(manifest_path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for lineno, raw in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\s+", line, maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"Malformed manifest line {lineno}: {raw}")
        digest, rel_path = parts[0].lower(), parts[1].lstrip("*").strip()
        entries[rel_path] = digest
    return entries


def extract_bitcoin_heights(ots_bytes: bytes) -> list[int]:
    heights: list[int] = []
    pos = 0
    while True:
        idx = ots_bytes.find(BTC_ATTESTATION_TAG, pos)
        if idx == -1:
            break
        plen = ots_bytes[idx + 8]
        val, shift = 0, 0
        for b in ots_bytes[idx + 9 : idx + 9 + plen]:
            val |= (b & 0x7F) << shift
            shift += 7
            if not (b & 0x80):
                break
        heights.append(val)
        pos = idx + 9 + plen
    return heights


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    v23_dir = repo_root / "demos" / "05_v2_3_trl4_hardened"
    manifest_path = v23_dir / "v2_3_release_sha256.txt"
    ots_path = v23_dir / "v2_3_release_sha256.txt.ots"

    if not manifest_path.is_file() or not ots_path.is_file():
        print("ERROR: Missing V2.3 manifest or .ots proof file.", file=sys.stderr)
        return 1

    manifest = parse_manifest(manifest_path)
    public_map = {
        "RELEASE_NOTES_V2_3.md": repo_root / "RELEASE_NOTES_V2_3.md",
        "docs/PREREGISTRATION_V2_3_HIP.json": v23_dir / "PREREGISTRATION_V2_3_HIP.json",
        "docs/PREREGISTRATION_V2_3_BOLTED.json": v23_dir / "PREREGISTRATION_V2_3_BOLTED.json",
        "results/v2_3_hip_v2_val_prefreeze.json": v23_dir / "v2_3_hip_v2_val_prefreeze.json",
        "results/v2_3_hip_single_pass_results.json": v23_dir / "v2_3_hip_single_pass_results.json",
        "results/v2_3_hip_single_pass_lock.json": v23_dir / "v2_3_hip_single_pass_lock.json",
        "results/v2_3_bolted_clevis_prefreeze.json": v23_dir / "v2_3_bolted_clevis_prefreeze.json",
        "results/v2_3_bolted_single_pass_results.json": v23_dir / "v2_3_bolted_single_pass_results.json",
        "results/v2_3_bolted_single_pass_lock.json": v23_dir / "v2_3_bolted_single_pass_lock.json",
        "results/v2_3_sfc_data_manifest.json": v23_dir / "v2_3_sfc_data_manifest.json",
        "results/v2_3_sfc_fea_parity_gci.json": v23_dir / "v2_3_sfc_fea_parity_gci.json",
        "results/v2_3_sfc_experimental_vv40_report.json": v23_dir / "v2_3_sfc_experimental_vv40_report.json",
        "results/v2_3_sfc_experimental_vv40_report.md": v23_dir / "v2_3_sfc_experimental_vv40_report.md",
        "results/v2_3_trl45_closure_verification.json": v23_dir / "v2_3_trl45_closure_verification.json",
    }

    print(f"== 1. V2.3 Public Evidence SHA-256 Check ({len(public_map)}/{len(manifest)} manifest entries published) ==")
    ok_count = 0
    fail_count = 0
    for manifest_key, local_path in public_map.items():
        expected = manifest.get(manifest_key)
        if expected is None:
            print(f"ERROR    Not listed in manifest: {manifest_key}", file=sys.stderr)
            fail_count += 1
            continue
        if not local_path.is_file():
            print(f"MISSING  {local_path.relative_to(repo_root)}", file=sys.stderr)
            fail_count += 1
            continue
        actual = sha256_file(local_path)
        if actual != expected:
            print(
                f"MISMATCH {manifest_key}\n  expected: {expected}\n  actual:   {actual}",
                file=sys.stderr,
            )
            fail_count += 1
        else:
            print(f"OK       {manifest_key} ({local_path.stat().st_size:,} B)")
            ok_count += 1

    omitted = len(manifest) - len(public_map)
    print(f"Summary: {ok_count}/{len(public_map)} published entries verified, {omitted} private weight/runtime entries omitted.\n")

    print("== 2. Bitcoin OpenTimestamps Proof Inspection ==")
    manifest_digest = hashlib.sha256(manifest_path.read_bytes()).digest()
    ots_bytes = ots_path.read_bytes()
    magic_ok = ots_bytes.startswith(OTS_MAGIC)
    digest_ok = manifest_digest in ots_bytes
    heights = extract_bitcoin_heights(ots_bytes)
    print(f"  Manifest SHA-256 : {manifest_digest.hex()}")
    print(f"  OTS header valid : {magic_ok}")
    print(f"  Digest matched   : {digest_ok}")
    print(f"  Bitcoin block(s) : {heights}\n")
    if not (magic_ok and digest_ok and 981831 in heights):
        print("ERROR: OpenTimestamps proof validation failed.", file=sys.stderr)
        return 1

    print("== 3. Sealed V2.3 Summary Metrics ==")
    closure = json.loads((v23_dir / "v2_3_trl45_closure_verification.json").read_text(encoding="utf-8"))
    hip = closure["lot_a_debts_closed"]["debt_2b_hip_v2_clean_retrain_and_stratum_alpha"]["blind_test_200"]
    bolted = closure["lot_a_debts_closed"]["debt_2c_bolted_clevis_mixed_tolerance"]["blind_test_200"]
    sfc1 = closure["lot_b_sfc2_type_a_physical_validation"]["layer1_fea_oracle"]
    sfc2 = closure["lot_b_sfc2_type_a_physical_validation"]["layer2_learned_surrogate_direct_physical_validation"]

    print(f"  Maturity scope   : {closure['current_level']} ({closure['target_os_scope']})")
    print(
        f"  hip_v2 test_200  : H1={hip['h1_pass_rate']*100:.1f}%, cov={hip['conformal_global_cov']*100:.1f}%, "
        f"Q2={hip['conformal_q2_cov']*100:.1f}%, OOD={hip['ood_300_flagged']}/300, "
        f"raw PEEQ recall={hip['peeq_tp_over_n_pos']} ({hip['peeq_recall_raw']*100:.2f}%)"
    )
    print(
        f"  bolted test_200  : f_served={bolted['f_served_mixed']*100:.1f}% ({bolted['n_served_mixed']}/200, "
        f"speedup={bolted['S_campagne_mixed_vs_oracle_x']:.3f}x), cov={bolted['simultaneous_cov_in_domain']*100:.2f}%, "
        f"OOD={bolted['ood_300_flagged']}/300"
    )
    print(
        f"  SFC2 Layer 1     : dual-solver F(u) L2={sfc1['dual_solver_curve_l2_pct']:.3f}%, "
        f"GCI={sfc1['roache_max_gci_fine_pct']:.3f}%, blind TD err={sfc1['blind_td_mean_rel_err_pct']:.2f}% "
        f"({sfc1['blind_td_within_U_val_95']} in U_val_95)"
    )
    print(
        f"  SFC2 Layer 2     : model={sfc2['selected_model']}, blind TD err={sfc2['blind_td_mean_rel_err_pct']:.2f}% "
        f"({sfc2['blind_td_within_U_val_surr_95_triangle']} in U_val_surr_95), "
        f"indiv={sfc2['individual_coupons_simultaneous_covered']}, OOD={sfc2['ood_and_post_peak_invalidation']}"
    )

    if fail_count > 0:
        return 1
    print("\nALL V2.3 PUBLIC EVIDENCE CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
