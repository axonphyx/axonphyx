#!/usr/bin/env python3
"""Independent apple-to-apple CalculiX (ccx) cross-check for AXONPHYX public decks.

Runs /usr/bin/ccx in an isolated temporary directory on both exported C3D10 decks
and compares the embedded AXONPHYX nodal fields (u, T - T0, interior sigma_vm)
against the live CalculiX 2.21 solution using relative L2 error and Pearson correlation.
Uses Python 3 standard library only (no NumPy required).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def _extract_embedded_results(inp_text: str) -> dict:
    chunks: list[str] = []
    inside = False
    for raw in inp_text.splitlines():
        s = raw.strip()
        if s == "** AXONPHYX_RESULTS_BEGIN":
            inside = True
            continue
        if s == "** AXONPHYX_RESULTS_END":
            break
        if inside:
            chunks.append(s[3:] if s.startswith("** ") else s.lstrip("*").strip())
    if not chunks:
        raise RuntimeError("No embedded AXONPHYX_RESULTS block found in .inp file.")
    return json.loads("".join(chunks))


def _parse_inp_mesh_and_fixed(inp_text: str) -> tuple[list[tuple[float, float, float]], list[list[int]], set[int]]:
    nodes: list[tuple[float, float, float]] = []
    conn: list[list[int]] = []
    nsets: dict[str, list[int]] = {}
    fixed_targets: list[str] = []
    section = ""
    cur_nset = ""
    buf = ""
    for raw in inp_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("**"):
            continue
        if line.startswith("*"):
            up = line.upper()
            head = up.split(",")[0].strip()
            section = head
            buf = ""
            if head == "*NSET":
                for part in up.split(",")[1:]:
                    if "NSET=" in part:
                        cur_nset = part.split("=", 1)[1].strip()
                        nsets.setdefault(cur_nset, [])
            continue
        if section == "*NODE":
            toks = [t.strip() for t in line.split(",") if t.strip()]
            if len(toks) >= 4:
                nodes.append((float(toks[1]), float(toks[2]), float(toks[3])))
        elif section == "*ELEMENT":
            buf = (buf + " " + line).strip()
            toks = [t for t in buf.replace(",", " ").split() if t]
            if len(toks) >= 11:
                conn.append([int(t) - 1 for t in toks[1:11]])
                buf = ""
        elif section == "*NSET" and cur_nset:
            for t in line.replace(",", " ").split():
                if t.isdigit():
                    nsets[cur_nset].append(int(t) - 1)
        elif section == "*BOUNDARY":
            toks = [t.strip() for t in line.split(",") if t.strip()]
            if toks:
                fixed_targets.append(toks[0].upper())

    fixed_ids: set[int] = set()
    for tgt in fixed_targets:
        if tgt in nsets:
            fixed_ids.update(nsets[tgt])
        elif tgt.isdigit():
            fixed_ids.add(int(tgt) - 1)
    return nodes, conn, fixed_ids


def _parse_ccx_dat(dat_path: Path, n_nodes: int, t0_k: float = 293.0):
    u = [[0.0, 0.0, 0.0] for _ in range(n_nodes)]
    T = [t0_k for _ in range(n_nodes)]
    vm_elem: dict[int, list[float]] = {}
    mode = ""
    for line in dat_path.read_text(encoding="utf-8", errors="replace").splitlines():
        lo = line.lower()
        if "displacements (vx,vy,vz)" in lo:
            mode = "U"
            continue
        if "temperatures for set" in lo:
            mode = "NT"
            continue
        if "stresses (elem, integ.pnt." in lo:
            mode = "S"
            vm_elem.clear()
            continue
        toks = line.split()
        if not toks:
            continue
        if mode == "U" and len(toks) == 4 and toks[0].isdigit():
            idx = int(toks[0]) - 1
            if 0 <= idx < n_nodes:
                u[idx] = [float(toks[1]), float(toks[2]), float(toks[3])]
        elif mode == "NT" and len(toks) == 2 and toks[0].isdigit():
            idx = int(toks[0]) - 1
            if 0 <= idx < n_nodes:
                T[idx] = float(toks[1])
        elif mode == "S" and len(toks) == 8 and toks[0].isdigit() and toks[1].isdigit():
            eid = int(toks[0]) - 1
            sxx, syy, szz, sxy, sxz, syz = (float(toks[i]) for i in range(2, 8))
            vm = math.sqrt(
                max(0.0, 0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3.0 * (sxy ** 2 + sxz ** 2 + syz ** 2))
            )
            vm_elem.setdefault(eid, []).append(vm)
    return u, T, vm_elem


def _pearson(a: list[float], b: list[float]) -> float:
    n = len(a)
    if n < 2:
        return 0.0
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / max(da * db, 1e-18)


def _percentile(vals: list[float], pct: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    k = (len(s) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return s[int(k)]
    return s[f] * (c - k) + s[c] * (k - f)


def check_deck(inp_path: Path, is_thermal: bool, ccx_bin: str, threads: int, tol_l2: float) -> bool:
    stem = inp_path.stem
    inp_text = inp_path.read_text(encoding="utf-8")
    res = _extract_embedded_results(inp_text)
    nodes, conn, fixed_ids = _parse_inp_mesh_and_fixed(inp_text)
    n_nodes = len(nodes)

    with tempfile.TemporaryDirectory(prefix=f"axonphyx_ccx_{stem}_") as td:
        td_path = Path(td)
        (td_path / f"{stem}.inp").write_text(inp_text, encoding="utf-8")
        env = dict(os.environ, OMP_NUM_THREADS=str(threads))
        t0 = time.perf_counter()
        proc = subprocess.run([ccx_bin, stem], cwd=td_path, env=env, capture_output=True, text=True, timeout=300)
        dt = time.perf_counter() - t0
        all_lines = (proc.stdout + "\n" + proc.stderr).splitlines()
        errs = [l for l in all_lines if "*ERROR" in l]
        warns = [l for l in all_lines if "*WARNING" in l]
        print(f"\n== Cross-Check: {stem} ({n_nodes:,} nodes, {len(conn):,} C3D10) ==")
        print(f"  ccx exit={proc.returncode}, time={dt:.2f} s, errors={len(errs)}, warnings={len(warns)}")
        if proc.returncode != 0 or errs:
            for e in errs[:5]:
                print("  CCX ERROR:", e, file=sys.stderr)
            return False

        u_ccx, T_ccx, vm_elem_ccx = _parse_ccx_dat(td_path / f"{stem}.dat", n_nodes, t0_k=293.0)
        _arr = lambda obj: obj["data"] if isinstance(obj, dict) and "data" in obj else obj
        u_ax = _arr(res["u"])
        svm_ax = _arr(res["sigma_vm"])
        T_ax = _arr(res["temp_k"])

        # Nodal projection of CalculiX element GP Von Mises (matches AXONPHYX nodal averaging)
        svm_ccx = [0.0] * n_nodes
        cnt = [0] * n_nodes
        for eid, vals in vm_elem_ccx.items():
            if 0 <= eid < len(conn):
                vm_mean = sum(vals) / len(vals)
                for ni in conn[eid]:
                    svm_ccx[ni] += vm_mean
                    cnt[ni] += 1
        for i in range(n_nodes):
            if cnt[i] > 0:
                svm_ccx[i] /= cnt[i]

        # Displacement L2 relative error & correlation
        num_u = math.sqrt(sum((u_ax[i][d] - u_ccx[i][d]) ** 2 for i in range(n_nodes) for d in range(3)))
        den_u = math.sqrt(sum(u_ccx[i][d] ** 2 for i in range(n_nodes) for d in range(3)))
        rel_l2_u = num_u / max(den_u, 1e-18)
        un_ax = [math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) for v in u_ax]
        un_ccx = [math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) for v in u_ccx]
        corr_u = _pearson(un_ax, un_ccx)
        print(
            f"  Displacement |u|_max: AXONPHYX={max(un_ax):.5f} mm vs ccx={max(un_ccx):.5f} mm | "
            f"rel_L2(u)={rel_l2_u:.3%} | corr={corr_u:.6f}"
        )

        # Interior Von Mises (excluding clamped boundary singularities)
        bulk_idx = [
            i for i in range(n_nodes)
            if i not in fixed_ids and (is_thermal or (-90.0 < nodes[i][0] < 20.0))
        ]
        sb_ax = [float(svm_ax[i]) for i in bulk_idx]
        sb_ccx = [float(svm_ccx[i]) for i in bulk_idx]
        num_s = math.sqrt(sum((a - b) ** 2 for a, b in zip(sb_ax, sb_ccx)))
        den_s = math.sqrt(sum(b ** 2 for b in sb_ccx))
        rel_l2_s = num_s / max(den_s, 1e-18)
        corr_s = _pearson(sb_ax, sb_ccx)
        print(
            f"  Interior sigma_vm (excl. BCs): p99 AXONPHYX={_percentile(sb_ax, 99):.2f} vs "
            f"ccx={_percentile(sb_ccx, 99):.2f} MPa | rel_L2={rel_l2_s:.3%} | corr={corr_s:.6f}"
        )

        ok = (rel_l2_u <= tol_l2) and (rel_l2_s <= tol_l2)
        if is_thermal:
            dT_ax = [float(T_ax[i]) - 293.0 for i in range(n_nodes)]
            dT_ccx = [float(T_ccx[i]) - 293.0 for i in range(n_nodes)]
            num_t = math.sqrt(sum((a - b) ** 2 for a, b in zip(dT_ax, dT_ccx)))
            den_t = math.sqrt(sum(b ** 2 for b in dT_ccx))
            rel_l2_dt = num_t / max(den_t, 1e-18)
            corr_t = _pearson(dT_ax, dT_ccx)
            print(
                f"  Temperature T_max: AXONPHYX={max(T_ax):.3f} K vs ccx={max(T_ccx):.3f} K "
                f"(diff={max(T_ax) - max(T_ccx):+.3f} K) | rel_L2(T-T0)={rel_l2_dt:.3%} | corr={corr_t:.6f}"
            )
            ok = ok and (rel_l2_dt <= tol_l2)
        print(f"  PARITY GATE (< {tol_l2:.1%} L2): {'PASS' if ok else 'FAIL'}")
        return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Cross-check AXONPHYX exported decks against CalculiX (ccx).")
    parser.add_argument("--demos-dir", type=Path, default=Path(__file__).resolve().parents[1] / "demos")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--tol-l2", type=float, default=0.05)
    args = parser.parse_args()

    ccx_bin = shutil.which("ccx")
    if not ccx_bin:
        print("ERROR: CalculiX ('ccx') not found in PATH.", file=sys.stderr)
        return 1

    demos = args.demos_dir.resolve()
    ok1 = check_deck(demos / "01_medical_hip_morse_taper" / "medical_hip_stem_taper.inp", False, ccx_bin, args.threads, args.tol_l2)
    ok2 = check_deck(demos / "02_datacenter_liquid_manifold" / "datacenter_liquid_manifold.inp", True, ccx_bin, args.threads, args.tol_l2)
    if ok1 and ok2:
        print("\nALL CALCULIX CROSS-CHECKS PASSED (< 5% RELATIVE L2).")
        return 0
    print("\nCROSS-CHECK FAILED.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
