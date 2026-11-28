#!/usr/bin/env python3
"""Independent verification of AXONPHYX live outputs against closed-form solutions and CalculiX (ccx).

Uses Python 3 standard library + CalculiX (`ccx`) only (no proprietary code, no third-party packages).
Re-runs all 5 exported decks in `demos/03_verification_suite/` with `/usr/bin/ccx` and verifies
AXONPHYX's live solver outputs (`*_axonphyx.json`) against exact closed-form theory and `ccx`:
  1. Thick-walled Lame elastic cylinder (C3D8, 316L, plane strain) -> AXONPHYX vs Exact vs ccx
  2. 1D semi-infinite transient Robin conduction (C3D8, 316L, erfc) -> AXONPHYX vs Exact vs ccx
  3. 3D cantilever beam in bending (C3D10 quadratic, Ti-6Al-4V)    -> AXONPHYX vs Timoshenko vs ccx
  4. 2-body non-conforming frictional shrink-fit contact (mu=0.15) -> AXONPHYX Dual-Mortar vs Exact Lame vs ccx *CONTACT PAIR
  5. Elastoplastic thick-walled 316L cylinder (*PLASTIC Voce)      -> AXONPHYX J2 Voce vs ccx *PLASTIC (u, sigma_vm, PEEQ)
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SUITE_DIR = Path(__file__).resolve().parents[1] / "demos" / "03_verification_suite"


def _parse_inp_nodes_elems(inp_path: Path) -> tuple[list[tuple[float, float, float]], list[list[int]]]:
    nodes: list[tuple[float, float, float]] = []
    elems: list[list[int]] = []
    mode = ""
    for raw in inp_path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("**"):
            continue
        if s.startswith("*"):
            up = s.upper()
            if up.startswith("*NODE") and not up.startswith("*NODE PRINT") and not up.startswith("*NODE FILE"):
                mode = "NODE"
            elif up.startswith("*ELEMENT"):
                mode = "ELEM"
            else:
                mode = ""
            continue
        parts = [p.strip() for p in s.split(",") if p.strip()]
        if mode == "NODE" and len(parts) >= 4:
            nodes.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif mode == "ELEM" and len(parts) >= 5:
            elems.append([int(v) - 1 for v in parts[1:]])
    return nodes, elems


def _run_ccx_deck(inp_path: Path, n_nodes: int, n_elems: int) -> dict:
    with tempfile.TemporaryDirectory(prefix=f"axonphyx_v03_{inp_path.stem}_") as td:
        td_p = Path(td)
        stem = inp_path.stem
        shutil.copy2(inp_path, td_p / f"{stem}.inp")
        env = dict(os.environ, OMP_NUM_THREADS="2")
        proc = subprocess.run(["ccx", stem], cwd=td_p, env=env, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0 or "Job finished" not in proc.stdout:
            raise RuntimeError(f"ccx failed on {stem} (rc={proc.returncode}):\n{proc.stdout[-500:]}")
        if "*ERROR" in proc.stdout:
            raise RuntimeError(f"ccx reported *ERROR on {stem}:\n{proc.stdout[-500:]}")

        dat_text = (td_p / f"{stem}.dat").read_text(encoding="utf-8", errors="replace")
        u = [(0.0, 0.0, 0.0)] * n_nodes
        nt = [0.0] * n_nodes
        s_acc = [[0.0] * 6 for _ in range(n_elems)]
        s_cnt = [0] * n_elems
        peeq_acc = [0.0] * n_elems
        peeq_cnt = [0] * n_elems
        cf_vectors: list[tuple[float, float, float]] = []
        mode = ""
        dat_lines = dat_text.splitlines()
        for idx_l, line in enumerate(dat_lines):
            lo = line.lower()
            if "total surface force" in lo:
                mode = ""
                for off in (1, 2, 3):
                    if idx_l + off < len(dat_lines):
                        ps = dat_lines[idx_l + off].split()
                        if len(ps) >= 3:
                            try:
                                cf_vectors.append((float(ps[0]), float(ps[1]), float(ps[2])))
                                break
                            except ValueError:
                                continue
                continue
            if "displacements (vx,vy,vz)" in lo:
                mode = "U"
                u = [(0.0, 0.0, 0.0)] * n_nodes
                continue
            if "temperatures for set" in lo:
                mode = "NT"
                nt = [0.0] * n_nodes
                continue
            if "stresses (elem, integ.pnt." in lo:
                mode = "S"
                s_acc = [[0.0] * 6 for _ in range(n_elems)]
                s_cnt = [0] * n_elems
                continue
            if "equivalent plastic strain" in lo:
                mode = "PEEQ"
                peeq_acc = [0.0] * n_elems
                peeq_cnt = [0] * n_elems
                continue
            toks = line.split()
            if not toks:
                continue
            if mode == "U" and len(toks) == 4 and toks[0].isdigit():
                u[int(toks[0]) - 1] = (float(toks[1]), float(toks[2]), float(toks[3]))
            elif mode == "NT" and len(toks) == 2 and toks[0].isdigit():
                nt[int(toks[0]) - 1] = float(toks[1])
            elif mode == "S" and len(toks) == 8 and toks[0].isdigit():
                ei = int(toks[0]) - 1
                for k in range(6):
                    s_acc[ei][k] += float(toks[2 + k])
                s_cnt[ei] += 1
            elif mode == "PEEQ" and len(toks) == 3 and toks[0].isdigit():
                ei = int(toks[0]) - 1
                peeq_acc[ei] += float(toks[2])
                peeq_cnt[ei] += 1

        s_el = [[s_acc[e][k] / max(s_cnt[e], 1) for k in range(6)] for e in range(n_elems)]
        peeq_el = [peeq_acc[e] / max(peeq_cnt[e], 1) for e in range(n_elems)]
        return {
            "u": u,
            "nt": nt,
            "s_el": s_el,
            "peeq_el": peeq_el,
            "cf_last": cf_vectors[-1] if cf_vectors else (0.0, 0.0, 0.0),
        }


def _rel_l2_1d(a: list[float], b: list[float]) -> float:
    err = sum((x - y) ** 2 for x, y in zip(a, b))
    ref = sum(y ** 2 for y in b)
    return math.sqrt(err / max(ref, 1e-30))


def _rel_l2_vec3(a: list, b: list) -> float:
    err = sum((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 + (x[2] - y[2]) ** 2 for x, y in zip(a, b))
    ref = sum(y[0] ** 2 + y[1] ** 2 + y[2] ** 2 for y in b)
    return math.sqrt(err / max(ref, 1e-30))


def verify_01_lame_elastic() -> bool:
    inp = SUITE_DIR / "01_lame_elastic_316l.inp"
    ax = json.loads((SUITE_DIR / "01_lame_elastic_316l_axonphyx.json").read_text(encoding="utf-8"))
    nodes, _ = _parse_inp_nodes_elems(inp)
    ccx = _run_ccx_deck(inp, ax["n_nodes"], ax["n_elems"])
    p = ax["params"]
    ri, ro, E, nu, pi = p["R_i_mm"], p["R_o_mm"], p["E_mpa"], p["nu"], p["p_i_mpa"]
    pref = (1.0 + nu) * pi * (ri ** 2) / (E * (ro ** 2 - ri ** 2))

    ur_ax, ur_ccx, ur_ex = [], [], []
    for i, (x, y, _z) in enumerate(nodes):
        r = math.hypot(x, y)
        ua = ax["u_nodal_mm"][i]
        uc = ccx["u"][i]
        ur_ax.append((ua[0] * x + ua[1] * y) / r)
        ur_ccx.append((uc[0] * x + uc[1] * y) / r)
        ur_ex.append(pref * ((1.0 - 2.0 * nu) * r + (ro ** 2) / r))

    e_ax_ex = _rel_l2_1d(ur_ax, ur_ex)
    e_ccx_ex = _rel_l2_1d(ur_ccx, ur_ex)
    e_ax_ccx = _rel_l2_vec3(ax["u_nodal_mm"], ccx["u"])
    ok = (e_ax_ex < 0.02) and (e_ccx_ex < 0.02) and (e_ax_ccx < 0.01)
    print(
        f"[1/5] Lame Elastic Cylinder (C3D8, 316L): "
        f"AXONPHYX vs Exact={e_ax_ex:.3%} | ccx vs Exact={e_ccx_ex:.3%} | AXONPHYX vs ccx={e_ax_ccx:.3%} -> {'PASS' if ok else 'FAIL'}"
    )
    return ok


def verify_02_robin_erfc() -> bool:
    inp = SUITE_DIR / "02_robin_1d_erfc_316l.inp"
    ax = json.loads((SUITE_DIR / "02_robin_1d_erfc_316l_axonphyx.json").read_text(encoding="utf-8"))
    nodes, _ = _parse_inp_nodes_elems(inp)
    ccx = _run_ccx_deck(inp, ax["n_nodes"], ax["n_elems"])
    p = ax["params"]
    alpha = p["k_w_mk"] / (p["rho_t_mm3"] * p["cp_mm2_s2k"])
    h_mm = p["h_w_m2k"] * 1e-3
    s_at = math.sqrt(alpha * p["t_end_s"])
    biot = h_mm * s_at / p["k_w_mk"]
    t0, tinf = p["T0_k"], p["T_inf_k"]

    dt_ax, dt_ccx, dt_ex = [], [], []
    for i, (x, _y, _z) in enumerate(nodes):
        eta = x / (2.0 * s_at)
        term2 = math.exp(h_mm * x / p["k_w_mk"] + biot ** 2) * math.erfc(eta + biot)
        dt_ex.append((tinf - t0) * (math.erfc(eta) - term2))
        dt_ax.append(ax["T_nodal_k"][i] - t0)
        dt_ccx.append(ccx["nt"][i] - t0)

    e_ax_ex = _rel_l2_1d(dt_ax, dt_ex)
    e_ccx_ex = _rel_l2_1d(dt_ccx, dt_ex)
    e_ax_ccx = _rel_l2_1d(dt_ax, dt_ccx)
    ok = (e_ax_ex < 0.02) and (e_ccx_ex < 0.02) and (e_ax_ccx < 0.01)
    print(
        f"[2/5] 1D Semi-Infinite Robin erfc (C3D8, 316L): T_surf AX={ax['T_nodal_k'][0]:.2f} K, ccx={ccx['nt'][0]:.2f} K, Exact={t0 + dt_ex[0]:.2f} K | "
        f"AX vs Exact={e_ax_ex:.3%} | AX vs ccx={e_ax_ccx:.3%} -> {'PASS' if ok else 'FAIL'}"
    )
    return ok


def verify_03_cantilever_c3d10() -> bool:
    inp = SUITE_DIR / "03_cantilever_timoshenko_c3d10.inp"
    ax = json.loads((SUITE_DIR / "03_cantilever_timoshenko_c3d10_axonphyx.json").read_text(encoding="utf-8"))
    ccx = _run_ccx_deck(inp, ax["n_nodes"], ax["n_elems"])
    p = ax["params"]
    L, b, h, E, nu, F = p["L_mm"], p["b_mm"], p["h_mm"], p["E_mpa"], p["nu"], p["F_n"]
    I = b * (h ** 3) / 12.0
    G = E / (2.0 * (1.0 + nu))
    uz_ex = (F * (L ** 3)) / (3.0 * E * I) + (F * L) / ((5.0 / 6.0) * G * b * h)
    tip0 = [tid - 1 for tid in ax["tip_node_ids_1based"]]
    uz_ax = sum(abs(ax["u_nodal_mm"][i][2]) for i in tip0) / len(tip0)
    uz_ccx = sum(abs(ccx["u"][i][2]) for i in tip0) / len(tip0)
    e_ax_ex = abs(uz_ax - uz_ex) / uz_ex
    e_ccx_ex = abs(uz_ccx - uz_ex) / uz_ex
    e_ax_ccx = _rel_l2_vec3(ax["u_nodal_mm"], ccx["u"])
    ok = (e_ax_ex < 0.03) and (e_ccx_ex < 0.03) and (e_ax_ccx < 0.01)
    print(
        f"[3/5] 3D Cantilever Beam (C3D10, Ti-6Al-4V): uz_tip AX={uz_ax:.4f}, ccx={uz_ccx:.4f}, Timoshenko={uz_ex:.4f} mm | "
        f"AX vs Exact={e_ax_ex:.3%} | AX vs ccx L2={e_ax_ccx:.3%} -> {'PASS' if ok else 'FAIL'}"
    )
    return ok


def verify_04_shrink_fit_2body_contact() -> bool:
    inp = SUITE_DIR / "04_shrink_fit_2body_contact.inp"
    ax = json.loads((SUITE_DIR / "04_shrink_fit_2body_contact_axonphyx.json").read_text(encoding="utf-8"))
    nodes, elems = _parse_inp_nodes_elems(inp)
    ccx = _run_ccx_deck(inp, ax["n_nodes"], ax["n_elems"])
    p = ax["params"]
    fx, fy, _ = ccx["cf_last"]
    pc_ccx = 0.5 * (abs(fx) + abs(fy)) / (p["R_c_mm"] * p["height_mm"])
    pc_ax = float(ax["axonphyx_p_contact_mean_mpa"])
    pc_ana = float(ax["analytical_lame_p_contact_mpa"])

    e1 = int(ax["n_elems_liner"])
    r_in, r_c, r_out, p_in = p["R_in_mm"], p["R_c_mm"], p["R_out_mm"], p["p_in_mpa"]
    srr_ccx, stt_ccx, srr_ex, stt_ex = [], [], [], []
    for e, en in enumerate(elems):
        xc = sum(nodes[n][0] for n in en) / len(en)
        yc = sum(nodes[n][1] for n in en) / len(en)
        r = max(math.hypot(xc, yc), 1e-12)
        ct, st = xc / r, yc / r
        s = ccx["s_el"][e]
        srr_ccx.append(s[0] * ct * ct + s[1] * st * st + 2.0 * s[3] * st * ct)
        stt_ccx.append(s[0] * st * st + s[1] * ct * ct - 2.0 * s[3] * st * ct)
        if e < e1:
            a = (p_in * r_in ** 2 - pc_ana * r_c ** 2) / (r_c ** 2 - r_in ** 2)
            b = (p_in - pc_ana) * (r_in ** 2 * r_c ** 2) / (r_c ** 2 - r_in ** 2)
        else:
            a = (pc_ana * r_c ** 2) / (r_out ** 2 - r_c ** 2)
            b = pc_ana * (r_c ** 2 * r_out ** 2) / (r_out ** 2 - r_c ** 2)
        srr_ex.append(a - b / (r * r))
        stt_ex.append(a + b / (r * r))

    def _ring_avg(vals: list[float]) -> list[float]:
        out = [sum(vals[ir * 80 : (ir + 1) * 80]) / 80.0 for ir in range(5)]
        out.extend(sum(vals[e1 + ir * 147 : e1 + (ir + 1) * 147]) / 147.0 for ir in range(6))
        return out

    e_ax_ana = abs(pc_ax - pc_ana) / pc_ana
    e_ax_ccx_pc = abs(pc_ax - pc_ccx) / max(pc_ccx, 1e-9)
    e_srr_ex = _rel_l2_1d(_ring_avg(ax["elem_sigma_rr_mpa"]), _ring_avg(srr_ex))
    e_stt_ex = _rel_l2_1d(_ring_avg(ax["elem_sigma_tt_mpa"]), _ring_avg(stt_ex))
    e_srr_ccx = _rel_l2_1d(_ring_avg(ax["elem_sigma_rr_mpa"]), _ring_avg(srr_ccx))
    e_stt_ccx = _rel_l2_1d(_ring_avg(ax["elem_sigma_tt_mpa"]), _ring_avg(stt_ccx))
    e_ax_ccx_u = _rel_l2_vec3(ax["u_nodal_mm"], ccx["u"])
    ok = (
        (e_ax_ana < 0.03)
        and (e_ax_ccx_pc < 0.03)
        and (e_srr_ex < 0.03)
        and (e_stt_ex < 0.04)
        and (e_srr_ccx < 0.05)
        and (e_stt_ccx < 0.05)
        and (e_ax_ccx_u < 0.05)
    )
    print(
        f"[4/5] 2-Body Non-Conforming Frictional Contact (mu=0.15): p_c AX={pc_ax:.2f} MPa, ccx *CONTACT PAIR={pc_ccx:.2f} MPa, Lame={pc_ana:.2f} MPa | "
        f"AX vs Lame (p_c={e_ax_ana:.2%}, srr={e_srr_ex:.2%}, stt={e_stt_ex:.2%}) | "
        f"AX vs ccx (p_c={e_ax_ccx_pc:.2%}, srr={e_srr_ccx:.2%}, stt={e_stt_ccx:.2%}, L2(u)={e_ax_ccx_u:.2%}) -> {'PASS' if ok else 'FAIL'}"
    )
    return ok


def verify_05_elastoplastic_lame_316l() -> bool:
    inp = SUITE_DIR / "05_elastoplastic_lame_316l.inp"
    ax = json.loads((SUITE_DIR / "05_elastoplastic_lame_316l_axonphyx.json").read_text(encoding="utf-8"))
    ccx = _run_ccx_deck(inp, ax["n_nodes"], ax["n_elems"])
    svm_ccx = [
        math.sqrt(
            0.5 * ((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[2] - s[0]) ** 2)
            + 3.0 * (s[3] ** 2 + s[4] ** 2 + s[5] ** 2)
        )
        for s in ccx["s_el"]
    ]
    e_u = _rel_l2_vec3(ax["u_nodal_mm"], ccx["u"])
    e_svm = _rel_l2_1d(ax["elem_sigma_vm_mpa"], svm_ccx)
    e_peeq = _rel_l2_1d(ax["elem_peeq"], ccx["peeq_el"])
    peeq_ax_max = max(ax["elem_peeq"])
    peeq_ccx_max = max(ccx["peeq_el"])
    y_ax = sum(1 for v in ax["elem_peeq"] if v > 1e-5)
    y_ccx = sum(1 for v in ccx["peeq_el"] if v > 1e-5)
    ok = (e_u < 0.02) and (e_svm < 0.02) and (e_peeq < 0.02) and (peeq_ax_max > 0.005)
    print(
        f"[5/5] Elastoplastic 316L Lame (*PLASTIC Voce, p_i=240 MPa): "
        f"L2(u)={e_u:.3%} | L2(sigma_vm)={e_svm:.3%} | L2(PEEQ)={e_peeq:.3%} "
        f"(PEEQ_max AX={peeq_ax_max:.5f} vs ccx={peeq_ccx_max:.5f}, yielded={y_ax}/{ax['n_elems']} vs {y_ccx}/{ax['n_elems']}) -> {'PASS' if ok else 'FAIL'}"
    )
    return ok


def main() -> int:
    if not shutil.which("ccx"):
        print("ERROR: CalculiX ('ccx') not found in PATH.", file=sys.stderr)
        return 1
    if not SUITE_DIR.is_dir():
        print(f"ERROR: Verification suite directory not found: {SUITE_DIR}", file=sys.stderr)
        return 1
    ok = verify_01_lame_elastic()
    ok = verify_02_robin_erfc() and ok
    ok = verify_03_cantilever_c3d10() and ok
    ok = verify_04_shrink_fit_2body_contact() and ok
    ok = verify_05_elastoplastic_lame_316l() and ok
    if ok:
        print("\nALL 5 AXONPHYX VERIFICATION BENCHMARKS (ANALYTICAL, 2-BODY CONTACT, ELASTOPLASTICITY) PASSED.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
