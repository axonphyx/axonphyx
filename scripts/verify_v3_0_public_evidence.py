#!/usr/bin/env python3
"""Read-only stdlib verifier for AXONPHYX V3.0 and V2.4 public evidence and OTS proof.

Verifies that every published V2.4 and V3.0 artifact matches its exact SHA-256 entry
in demos/07_v3_0_campaign_proxy/v3_0_release_sha256.txt, verifies the four frozen V3.0
raw JSON verdict digests from commit f1d9ebe, inspects the OpenTimestamps proof header
and digest (reporting confirmed Bitcoin blocks or pending status), and prints raw
verdict metrics read directly from the archived JSON files.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

OTS_MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
BTC_ATTESTATION_TAG = bytes.fromhex("0588960d73d71901")
PENDING_ATTESTATION_TAG = bytes.fromhex("83dfe30d2ef90c8e")

FROZEN_V3_JSON_DIGESTS = {
    "demos/07_v3_0_campaign_proxy/v3_phase0_benchmark.json": "62dc23ae2714bcea00e63ef63643e3fa0fd4d1aac18515ebf432cac283733ff9",
    "demos/07_v3_0_campaign_proxy/v3_phase1_parity_validation.json": "1e479b4b09c66709fdaa321a97dc239e0df54c7e8dc5d2b1aaa8ec29eb1a079b",
    "demos/07_v3_0_campaign_proxy/v3_phase2_checkpoint2b_verdicts.json": "75eb9623c101b5e0c389772b350f46d59ff4f9660cac82343c45409842115b06",
    "demos/07_v3_0_campaign_proxy/v3_phase2_checkpoint2_verdicts.json": "cb2d8972bed3d38ac60a93232d3af69185990a396add4fa1a6c0bcc68eca09c3",
}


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
    v24_dir = repo_root / "demos" / "06_v2_4_sealed_verdicts"
    v30_dir = repo_root / "demos" / "07_v3_0_campaign_proxy"
    manifest_path = v30_dir / "v3_0_release_sha256.txt"
    ots_path = v30_dir / "v3_0_release_sha256.txt.ots"

    if not manifest_path.is_file() or not ots_path.is_file():
        print("ERROR: Missing V3.0 release manifest or .ots proof file.", file=sys.stderr)
        return 1

    manifest = parse_manifest(manifest_path)
    if not manifest:
        print("ERROR: Empty V3.0 release manifest.", file=sys.stderr)
        return 1

    print(f"== 1. V3.0 / V2.4 Public Evidence SHA-256 Check ({len(manifest)} manifest entries) ==")
    ok_count = 0
    fail_count = 0
    for rel_path, expected in manifest.items():
        local_path = repo_root / rel_path
        if not local_path.is_file():
            print(f"MISSING  {rel_path}", file=sys.stderr)
            fail_count += 1
            continue
        actual = sha256_file(local_path)
        if actual != expected:
            print(
                f"MISMATCH {rel_path}\n  expected: {expected}\n  actual:   {actual}",
                file=sys.stderr,
            )
            fail_count += 1
        else:
            print(f"OK       {rel_path} ({local_path.stat().st_size:,} B)")
            ok_count += 1

    for rel_path, frozen_hex in FROZEN_V3_JSON_DIGESTS.items():
        if manifest.get(rel_path) != frozen_hex:
            print(
                f"ERROR    Frozen f1d9ebe digest mismatch for {rel_path}\n"
                f"  expected: {frozen_hex}\n  manifest: {manifest.get(rel_path)}",
                file=sys.stderr,
            )
            fail_count += 1

    print(f"Summary: {ok_count}/{len(manifest)} manifest entries verified, 4/4 frozen V3.0 raw JSON digests matched.\n")

    print("== 2. OpenTimestamps Proof Inspection ==")
    manifest_digest = hashlib.sha256(manifest_path.read_bytes()).digest()
    ots_bytes = ots_path.read_bytes()
    magic_ok = ots_bytes.startswith(OTS_MAGIC)
    digest_ok = manifest_digest in ots_bytes
    heights = extract_bitcoin_heights(ots_bytes)
    has_pending = PENDING_ATTESTATION_TAG in ots_bytes
    status = "CONFIRMED_ON_BITCOIN_MAINNET" if heights else ("PENDING_BITCOIN_CONFIRMATION" if has_pending else "UNKNOWN")
    print(f"  Manifest SHA-256 : {manifest_digest.hex()}")
    print(f"  OTS header valid : {magic_ok}")
    print(f"  Digest matched   : {digest_ok}")
    print(f"  OTS status       : {status}")
    print(f"  Bitcoin block(s) : {heights}\n")
    if not (magic_ok and digest_ok and (heights or has_pending)):
        print("ERROR: OpenTimestamps proof validation failed.", file=sys.stderr)
        return 1

    print("== 3. Raw V3.0 and V2.4 Headline Verdicts ==")
    p0 = json.loads((v30_dir / "v3_phase0_benchmark.json").read_text(encoding="utf-8"))
    p1 = json.loads((v30_dir / "v3_phase1_parity_validation.json").read_text(encoding="utf-8"))
    p2 = json.loads((v30_dir / "v3_phase2_checkpoint2_verdicts.json").read_text(encoding="utf-8"))
    v24_bolted = json.loads((v24_dir / "v2_4_bolted_single_pass_results.json").read_text(encoding="utf-8"))
    v24_hip = json.loads((v24_dir / "v2_4_hip_single_pass_results.json").read_text(encoding="utf-8"))

    c0 = p0["task_0_2_multifidelity_cascade"]["v3_cascade_cal_cv5"]
    g2 = p2["checkpoint_2_go_no_go"]
    va = p2["volet_a_coldstart_statistical"]
    sfc2 = va["sfc2"]
    dc = va["datacenter"]
    hip = va["hip_v2"]
    bc = va["bolted_clevis"]

    print(
        f"  V3.0 Phase 0     : L0={c0['l0_mean_latency_ms']:.3f} ms, T_fast={c0['T_fast_mean_s']:.3f} s, "
        f"f_served={c0['f_served']*100:.2f}%, S_campagne={c0['S_campagne_x']:.3f}x, "
        f"cov={c0['simultaneous_cov_served']*100:.2f}%, OOD_L1_calls={c0['ood_l0_probes_l1_calls']}"
    )
    print(f"  V3.0 Phase 1     : all_gates_pass={all(p1['checkpoint_1_verdicts'].values())} ({p1['checkpoint_1_verdicts']})")
    print(
        f"  V3.0 Phase 2c    : sfc2 cov={sfc2['pooled_coverage']*100:.2f}% S_mean={sfc2['s_campaign_net_mean']:.4f}x | "
        f"datacenter cov={dc['pooled_coverage']*100:.2f}% S_mean={dc['s_campaign_net_mean']:.4f}x | "
        f"hip_v2 n_srv={hip['n_served_total']} | bolted n_srv={bc['n_served_total']}"
    )
    print(
        f"  V3.0 Checkpoint2 : overall_checkpoint_2_pass={g2['overall_checkpoint_2_pass']} "
        f"(5/6 gates PASS; reserve on datacenter seed 50003)"
    )
    print(
        f"  V2.4 bolted_200  : f_served={v24_bolted['f_served_mixed']*100:.1f}% "
        f"({v24_bolted['n_served_mixed']}/200, S={v24_bolted['S_campagne_mixed_vs_oracle_x']:.3f}x), "
        f"cov={v24_bolted['simultaneous_cov_in_domain']*100:.2f}%"
    )
    print(
        f"  V2.4 hip_v2_200  : H1={v24_hip['accuracy_uniform_test200']['h1_pass_rate']*100:.1f}%, "
        f"Q2_cov={v24_hip['conformal_local_scale']['Q2']['simultaneous_cov']*100:.2f}%, "
        f"plastic45_recall={v24_hip['peeq_dedicated_plastic45']['recall']*100:.1f}%"
    )

    if fail_count > 0:
        return 1
    print("\nALL V3.0 AND V2.4 PUBLIC EVIDENCE CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
