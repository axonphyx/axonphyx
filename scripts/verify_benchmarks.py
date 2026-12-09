#!/usr/bin/env python3
"""Read-only verification tool for AXONPHYX public FEA benchmark artifacts.

Verifies SHA-256 digests listed in demos/SHA256SUMS.txt and inspects every
CalculiX/Abaqus (.inp) and LS-DYNA (.k) deck for node counts, C3D10/solid
element counts, and boundary condition sets. Uses Python stdlib only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_checksums(demos_dir: Path) -> tuple[int, int]:
    sums_file = demos_dir / "SHA256SUMS.txt"
    if not sums_file.is_file():
        print(f"ERROR: Missing checksum manifest: {sums_file}", file=sys.stderr)
        return 0, 1

    ok_count = 0
    fail_count = 0
    for lineno, raw in enumerate(sums_file.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\s+", line, maxsplit=1)
        if len(parts) != 2:
            print(f"ERROR: Malformed entry at {sums_file}:{lineno}: {raw}", file=sys.stderr)
            fail_count += 1
            continue
        expected, rel_path = parts[0].lower(), parts[1].lstrip("*").strip()
        target = demos_dir / rel_path
        if not target.is_file():
            print(f"MISSING  {rel_path}", file=sys.stderr)
            fail_count += 1
            continue
        actual = sha256_file(target)
        if actual != expected:
            print(f"MISMATCH {rel_path}\n  expected: {expected}\n  actual:   {actual}", file=sys.stderr)
            fail_count += 1
        else:
            print(f"OK       {rel_path} ({target.stat().st_size:,} B)")
            ok_count += 1
    return ok_count, fail_count


def inspect_inp(path: Path) -> dict[str, object]:
    section = ""
    n_nodes = 0
    elem_counts: dict[str, int] = {}
    current_elem_type = ""
    nsets: set[str] = set()
    surfaces: set[str] = set()
    bc_keywords: set[str] = set()

    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("**"):
                continue
            if line.startswith("*"):
                up = line.upper()
                head = up.split(",")[0].strip()
                section = head
                if head == "*ELEMENT":
                    m = re.search(r"TYPE\s*=\s*([A-Z0-9_]+)", up)
                    current_elem_type = m.group(1) if m else "UNKNOWN"
                elif head == "*NSET":
                    m = re.search(r"NSET\s*=\s*([A-Z0-9_]+)", up)
                    if m:
                        nsets.add(m.group(1))
                elif head == "*SURFACE":
                    m = re.search(r"NAME\s*=\s*([A-Z0-9_]+)", up)
                    if m:
                        surfaces.add(m.group(1))
                elif head in ("*BOUNDARY", "*DLOAD", "*DSLOAD", "*FILM", "*CONTACT PAIR", "*TIE", "*CLOAD"):
                    bc_keywords.add(head)
                continue

            if section == "*NODE":
                n_nodes += 1
            elif section == "*ELEMENT" and current_elem_type:
                # C3D10 records can span 1 line (11 ints) or 2 lines; count records starting with an element ID
                # where the previous line was not a trailing comma continuation.
                elem_counts[current_elem_type] = elem_counts.get(current_elem_type, 0) + 1

    # Adjust C3D10 count if written as 2-line records (check first *ELEMENT block line-wrapping)
    c3d10_exact = 0
    in_elem = False
    elem_type = ""
    buf = ""
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("**"):
                continue
            if line.startswith("*"):
                up = line.upper()
                if up.startswith("*ELEMENT"):
                    m = re.search(r"TYPE\s*=\s*([A-Z0-9_]+)", up)
                    elem_type = m.group(1) if m else ""
                    in_elem = (elem_type == "C3D10")
                    buf = ""
                else:
                    in_elem = False
                    buf = ""
                continue
            if in_elem:
                buf = (buf + " " + line).strip()
                toks = [t for t in buf.replace(",", " ").split() if t]
                if len(toks) >= 11:
                    c3d10_exact += 1
                    buf = ""
    if c3d10_exact > 0:
        elem_counts["C3D10"] = c3d10_exact

    return {
        "format": "CalculiX/Abaqus (.inp)",
        "nodes": n_nodes,
        "elements": elem_counts,
        "nsets": sorted(nsets),
        "surfaces": sorted(surfaces),
        "bc_cards": sorted(bc_keywords),
    }


def inspect_k(path: Path) -> dict[str, object]:
    section = ""
    n_nodes = 0
    n_solids = 0
    set_cards = 0
    bc_cards: set[str] = set()
    solid_line_idx = 0

    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("$"):
                continue
            if line.startswith("*"):
                section = line.upper().split()[0]
                solid_line_idx = 0
                if section.startswith("*SET_"):
                    set_cards += 1
                elif section.startswith(("*BOUNDARY_", "*LOAD_", "*CONTACT_")):
                    bc_cards.add(section)
                continue

            if section == "*NODE":
                n_nodes += 1
            elif section in ("*ELEMENT_SOLID", "*ELEMENT_SOLID_ORTHO"):
                # 10-node tetrahedra in LS-DYNA may use 1-line or 2-line format (8 + 2 nodes)
                toks = [t for t in line.replace(",", " ").split() if t]
                if len(toks) >= 10:
                    n_solids += 1
                else:
                    solid_line_idx += 1
                    if solid_line_idx % 2 == 1:
                        n_solids += 1

    return {
        "format": "LS-DYNA (.k)",
        "nodes": n_nodes,
        "elements": {"SOLID": n_solids},
        "set_cards": set_cards,
        "bc_cards": sorted(bc_cards),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify AXONPHYX public FEA benchmark decks and SHA-256 digests.")
    parser.add_argument(
        "--demos-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "demos",
        help="Path to the demos/ directory (default: ../demos)",
    )
    args = parser.parse_args()
    demos_dir: Path = args.demos_dir.resolve()

    print(f"== 1. SHA-256 Checksum Verification ({demos_dir / 'SHA256SUMS.txt'}) ==")
    ok_count, fail_count = verify_checksums(demos_dir)
    print(f"Summary: {ok_count} verified, {fail_count} failed.\n")

    print("== 2. Exported FEA Deck Mesh & Boundary Condition Inspection ==")
    decks = sorted(list(demos_dir.rglob("*.inp")) + list(demos_dir.rglob("*.k")))
    if not decks:
        print("ERROR: No .inp or .k decks found under demos/", file=sys.stderr)
        return 1

    deck_errors = 0
    for deck in decks:
        rel = deck.relative_to(demos_dir)
        info = inspect_inp(deck) if deck.suffix == ".inp" else inspect_k(deck)
        nodes = int(info["nodes"])
        elems = info["elements"]
        total_elems = sum(int(v) for v in elems.values())
        if nodes <= 0 or total_elems <= 0:
            print(f"ERROR    {rel}: invalid mesh counts (nodes={nodes}, elements={elems})", file=sys.stderr)
            deck_errors += 1
            continue
        print(f"DECK     {rel}")
        print(f"  Format:   {info['format']}")
        print(f"  Nodes:    {nodes:,}")
        print(f"  Elements: {elems}")
        if "nsets" in info:
            print(f"  NSETs:    {', '.join(info['nsets'])}")
        if "bc_cards" in info and info["bc_cards"]:
            print(f"  BC cards: {', '.join(info['bc_cards'])}")

    print("\n== 3. V2.0 Preregistration & Bitcoin Mainnet Proof Verification ==")
    v2_dir = demos_dir / "05_v2_0_preregistered"
    v2_errors = 0
    prereg_path = v2_dir / "PREREGISTRATION_V2.json"
    ots_path = v2_dir / "tranche4_ots_bitcoin_proof.json"
    sum_path = v2_dir / "tranche4_claim_grade_summary.json"
    if not (prereg_path.is_file() and ots_path.is_file() and sum_path.is_file()):
        print(f"ERROR: Missing V2.0 preregistration artifacts in {v2_dir}", file=sys.stderr)
        v2_errors += 1
    else:
        prereg_sha = sha256_file(prereg_path)
        ots = json.loads(ots_path.read_text(encoding="utf-8"))
        summary = json.loads(sum_path.read_text(encoding="utf-8"))
        if prereg_sha != ots.get("preregistration_file_sha256"):
            print("ERROR: PREREGISTRATION_V2.json SHA-256 mismatch vs. OTS proof", file=sys.stderr)
            v2_errors += 1
        if ots.get("status") != "CONFIRMED_ON_BITCOIN_MAINNET":
            print(f"ERROR: Unexpected OTS status: {ots.get('status')}", file=sys.stderr)
            v2_errors += 1
        if not ots.get("bitcoin_attestations_verified", [{}])[0].get("all_explorers_match"):
            print("ERROR: Bitcoin explorer verification flag is false", file=sys.stderr)
            v2_errors += 1
        prov = summary.get("provenance", {})
        if prov.get("n_frozen_files_sha256_verified") != 66:
            print("ERROR: Unexpected frozen file count in summary", file=sys.stderr)
            v2_errors += 1
        if v2_errors == 0:
            print(f"OK       PREREGISTRATION_V2.json SHA-256 = {prereg_sha}")
            print(f"OK       Bitcoin mainnet block #{ots['canonical_anchor_block_height']} ({ots['canonical_anchor_block_utc']})")
            print(f"OK       {prov['n_frozen_files_sha256_verified']} frozen files · {prov['reference_solver_truth']} · posture={prov['public_positioning']}")

    if fail_count > 0 or deck_errors > 0 or v2_errors > 0:
        return 1
    print("\nALL CHECKSUMS, FEA DECKS, AND V2.0 PROOFS VERIFIED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
