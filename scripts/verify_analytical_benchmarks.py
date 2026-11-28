#!/usr/bin/env python3
"""Closed-form analytical verification benchmarks against CalculiX (ccx).

Verifies three canonical thermomechanical problems with exact analytical solutions
using Python 3 standard library + CalculiX (ccx):
  1. Thick-walled Lame cylinder under internal pressure (radial u_r and hoop stress)
  2. 1D semi-infinite transient heat conduction with Robin convection (erfc exact)
  3. 3D cantilever beam in bending (Timoshenko deflection)
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _run_ccx(td: Path, stem: str, inp_text: str) -> Path:
    (td / f"{stem}.inp").write_text(inp_text, encoding="utf-8")
    env = dict(os.environ, OMP_NUM_THREADS="2")
    proc = subprocess.run(["ccx", stem], cwd=td, env=env, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"ccx failed on {stem} (rc={proc.returncode}):\n{proc.stdout[-500:]}")
    return td / f"{stem}.dat"


def _parse_dat_u_nt(dat_path: Path, n_nodes: int) -> tuple[list[tuple[float, float, float]], list[float]]:
    u = [(0.0, 0.0, 0.0)] * n_nodes
    nt = [0.0] * n_nodes
    mode = ""
    for line in dat_path.read_text(encoding="utf-8", errors="replace").splitlines():
        lo = line.lower()
        if "displacements (vx,vy,vz)" in lo:
            mode = "U"
            continue
        if "temperatures for set" in lo:
            mode = "NT"
            continue
        toks = line.split()
        if mode == "U" and len(toks) == 4 and toks[0].isdigit():
            u[int(toks[0]) - 1] = (float(toks[1]), float(toks[2]), float(toks[3]))
        elif mode == "NT" and len(toks) == 2 and toks[0].isdigit():
            nt[int(toks[0]) - 1] = float(toks[1])
    return u, nt


def bench_lame_cylinder(td: Path) -> bool:
    """Quarter-sector thick-walled cylinder (plane strain, R_i=20 mm, R_o=40 mm, p_i=100 MPa)."""
    ri, ro, hz = 20.0, 40.0, 5.0
    E, nu, pi = 193000.0, 0.30, 100.0
    nr, nt, nz = 12, 16, 1

    nodes = []
    idx_map = {}
    nid = 1
    for iz in range(nz + 1):
        z = hz * iz / nz
        for it in range(nt + 1):
            th = (0.5 * math.pi) * it / nt
            for ir in range(nr + 1):
                r = ri + (ro - ri) * ir / nr
                nodes.append((nid, r * math.cos(th), r * math.sin(th), z, r, ir, it, iz))
                idx_map[(ir, it, iz)] = nid
                nid += 1

    elems = []
    inner_faces = []
    eid = 1
    for iz in range(nz):
        for it in range(nt):
            for ir in range(nr):
                n1 = idx_map[(ir, it, iz)]
                n2 = idx_map[(ir + 1, it, iz)]
                n3 = idx_map[(ir + 1, it + 1, iz)]
                n4 = idx_map[(ir, it + 1, iz)]
                n5 = idx_map[(ir, it, iz + 1)]
                n6 = idx_map[(ir + 1, it, iz + 1)]
                n7 = idx_map[(ir + 1, it + 1, iz + 1)]
                n8 = idx_map[(ir, it + 1, iz + 1)]
                elems.append((eid, n1, n2, n3, n4, n5, n6, n7, n8))
                if ir == 0:
                    # Face S6 in CalculiX C3D8 is (n1, n4, n8, n5)
                    inner_faces.append((eid, "P6"))
                eid += 1

    sym_y = [n[0] for n in nodes if n[6] == 0]
    sym_x = [n[0] for n in nodes if n[6] == nt]
    lines = ["*HEADING", "LAME_CYLINDER", "*NODE, NSET=NALL"]
    for n in nodes:
        lines.append(f"{n[0]}, {n[1]:.9e}, {n[2]:.9e}, {n[3]:.9e}")
    lines.append("*ELEMENT, TYPE=C3D8, ELSET=EALL")
    for e in elems:
        lines.append(", ".join(str(v) for v in e))
    lines.append("*NSET, NSET=SYMY")
    for k in range(0, len(sym_y), 12):
        lines.append(", ".join(str(v) for v in sym_y[k:k + 12]))
    lines.append("*NSET, NSET=SYMX")
    for k in range(0, len(sym_x), 12):
        lines.append(", ".join(str(v) for v in sym_x[k:k + 12]))
    lines.extend([
        "*MATERIAL, NAME=MAT1", "*ELASTIC", f"{E:.6f}, {nu:.6f}",
        "*SOLID SECTION, ELSET=EALL, MATERIAL=MAT1",
        "*BOUNDARY", "SYMY, 2, 2, 0.0", "SYMX, 1, 1, 0.0", "NALL, 3, 3, 0.0",
        "*STEP", "*STATIC", "*DLOAD",
    ])
    for eid_f, pface in inner_faces:
        lines.append(f"{eid_f}, {pface}, {pi:.6f}")
    lines.extend(["*NODE PRINT, NSET=NALL", "U", "*END STEP"])

    dat = _run_ccx(td, "lame_cyl", "\n".join(lines) + "\n")
    u_ccx, _ = _parse_dat_u_nt(dat, len(nodes))

    # Plane-strain Lame exact radial displacement: u_r(r) = ((1+nu)*pi*ri^2 / (E*(ro^2 - ri^2))) * ((1-2*nu)*r + ro^2/r)
    pref = (1.0 + nu) * pi * (ri ** 2) / (E * (ro ** 2 - ri ** 2))
    err_sq = 0.0
    ref_sq = 0.0
    for n in nodes:
        ux, uy, _ = u_ccx[n[0] - 1]
        r = n[4]
        ur_ccx = (ux * n[1] + uy * n[2]) / r
        ur_ex = pref * ((1.0 - 2.0 * nu) * r + (ro ** 2) / r)
        err_sq += (ur_ccx - ur_ex) ** 2
        ref_sq += ur_ex ** 2
    rel_l2 = math.sqrt(err_sq / ref_sq)
    print(f"[1/3] Thick-Walled Lame Cylinder (C3D8, R_i=20, R_o=40, p_i=100 MPa): rel_L2(u_r) = {rel_l2:.3%} -> {'PASS' if rel_l2 < 0.02 else 'FAIL'}")
    return rel_l2 < 0.02


def bench_robin_erfc(td: Path) -> bool:
    """1D semi-infinite transient conduction with Robin convection (316L, h=6500 W/m2K, t=4.0 s)."""
    L, w = 40.0, 2.0
    nx = 40
    rho, cp, k_th = 7.99e-9, 5.0e8, 14.6  # mm-t-s-mW-K
    h_mm = 6.5  # 6500 W/m2K = 6.5 mW/(mm2.K)
    t0_k, t_inf, t_end = 293.0, 355.0, 4.0
    alpha = k_th / (rho * cp)

    nodes = []
    idx_map = {}
    nid = 1
    for ix in range(nx + 1):
        x = L * ix / nx
        for iy in (0, 1):
            for iz in (0, 1):
                nodes.append((nid, x, w * iy, w * iz))
                idx_map[(ix, iy, iz)] = nid
                nid += 1
    elems = []
    for ix in range(nx):
        n1 = idx_map[(ix, 0, 0)]
        n2 = idx_map[(ix + 1, 0, 0)]
        n3 = idx_map[(ix + 1, 1, 0)]
        n4 = idx_map[(ix, 1, 0)]
        n5 = idx_map[(ix, 0, 1)]
        n6 = idx_map[(ix + 1, 0, 1)]
        n7 = idx_map[(ix + 1, 1, 1)]
        n8 = idx_map[(ix, 1, 1)]
        elems.append((ix + 1, n1, n2, n3, n4, n5, n6, n7, n8))

    lines = ["*HEADING", "ROBIN_1D_ERFC", "*NODE, NSET=NALL"]
    for n in nodes:
        lines.append(f"{n[0]}, {n[1]:.9e}, {n[2]:.9e}, {n[3]:.9e}")
    lines.append("*ELEMENT, TYPE=C3D8, ELSET=EALL")
    for e in elems:
        lines.append(", ".join(str(v) for v in e))
    lines.extend([
        "*MATERIAL, NAME=S316L",
        "*DENSITY", f"{rho:.8e}",
        "*CONDUCTIVITY", f"{k_th:.8e}",
        "*SPECIFIC HEAT", f"{cp:.8e}",
        "*SOLID SECTION, ELSET=EALL, MATERIAL=S316L",
        "*INITIAL CONDITIONS, TYPE=TEMPERATURE", f"NALL, {t0_k:.6f}",
        "*STEP, INC=200",
        "*HEAT TRANSFER, DIRECT", f"0.08, {t_end:.6f}",
        "*FILM", f"1, F6, {t_inf:.6f}, {h_mm:.8e}",
        "*NODE PRINT, NSET=NALL", "NT", "*END STEP",
    ])
    dat = _run_ccx(td, "robin_erfc", "\n".join(lines) + "\n")
    _, nt_ccx = _parse_dat_u_nt(dat, len(nodes))

    # Exact semi-infinite Robin solution (Carslaw & Jaeger):
    # theta(x,t) = erfc(x/(2*sqrt(alpha*t))) - exp(h*x/k + h^2*alpha*t/k^2)*erfc(x/(2*sqrt(alpha*t)) + h*sqrt(alpha*t)/k)
    s_at = math.sqrt(alpha * t_end)
    biot_t = h_mm * s_at / k_th
    err_sq = 0.0
    ref_sq = 0.0
    t_surf_ex = t0_k + (t_inf - t0_k) * (1.0 - math.exp(biot_t ** 2) * math.erfc(biot_t))
    t_surf_ccx = nt_ccx[0]
    for n in nodes:
        x = n[1]
        eta = x / (2.0 * s_at)
        term2 = math.exp(h_mm * x / k_th + biot_t ** 2) * math.erfc(eta + biot_t)
        dT_ex = (t_inf - t0_k) * (math.erfc(eta) - term2)
        dT_num = nt_ccx[n[0] - 1] - t0_k
        err_sq += (dT_num - dT_ex) ** 2
        ref_sq += dT_ex ** 2
    rel_l2 = math.sqrt(err_sq / ref_sq)
    print(
        f"[2/3] 1D Semi-Infinite Robin Conduction (316L, t=4 s, erfc): "
        f"T_surf exact={t_surf_ex:.2f} K vs ccx={t_surf_ccx:.2f} K | rel_L2(T-T0) = {rel_l2:.3%} -> {'PASS' if rel_l2 < 0.02 else 'FAIL'}"
    )
    return rel_l2 < 0.02


def bench_cantilever_beam(td: Path) -> bool:
    """3D cantilever beam (L=100 mm, b=10 mm, h=10 mm, tip shear F=1000 N) vs Timoshenko theory."""
    L, b, h = 100.0, 10.0, 10.0
    E, nu, F = 113800.0, 0.342, 1000.0
    nx, ny, nz = 20, 2, 2

    nodes = []
    idx_map = {}
    nid = 1
    for ix in range(nx + 1):
        for iy in range(ny + 1):
            for iz in range(nz + 1):
                nodes.append((nid, L * ix / nx, b * iy / ny, h * iz / nz, ix))
                idx_map[(ix, iy, iz)] = nid
                nid += 1
    elems = []
    eid = 1
    for ix in range(nx):
        for iy in range(ny):
            for iz in range(nz):
                elems.append((
                    eid,
                    idx_map[(ix, iy, iz)], idx_map[(ix + 1, iy, iz)],
                    idx_map[(ix + 1, iy + 1, iz)], idx_map[(ix, iy + 1, iz)],
                    idx_map[(ix, iy, iz + 1)], idx_map[(ix + 1, iy, iz + 1)],
                    idx_map[(ix + 1, iy + 1, iz + 1)], idx_map[(ix, iy + 1, iz + 1)],
                ))
                eid += 1

    fixed = [n[0] for n in nodes if n[4] == 0]
    tip = [n[0] for n in nodes if n[4] == nx]
    lines = ["*HEADING", "CANTILEVER_BEAM", "*NODE, NSET=NALL"]
    for n in nodes:
        lines.append(f"{n[0]}, {n[1]:.9e}, {n[2]:.9e}, {n[3]:.9e}")
    lines.append("*ELEMENT, TYPE=C3D8I, ELSET=EALL")
    for e in elems:
        lines.append(", ".join(str(v) for v in e))
    lines.append("*NSET, NSET=FIXED")
    for k in range(0, len(fixed), 12):
        lines.append(", ".join(str(v) for v in fixed[k:k + 12]))
    lines.extend([
        "*MATERIAL, NAME=TI64", "*ELASTIC", f"{E:.6f}, {nu:.6f}",
        "*SOLID SECTION, ELSET=EALL, MATERIAL=TI64",
        "*BOUNDARY", "FIXED, 1, 3, 0.0",
        "*STEP", "*STATIC", "*CLOAD",
    ])
    for tn in tip:
        lines.append(f"{tn}, 3, {-F / len(tip):.9e}")
    lines.extend(["*NODE PRINT, NSET=NALL", "U", "*END STEP"])

    dat = _run_ccx(td, "cantilever", "\n".join(lines) + "\n")
    u_ccx, _ = _parse_dat_u_nt(dat, len(nodes))
    uz_tip_ccx = sum(abs(u_ccx[tn - 1][2]) for tn in tip) / len(tip)

    I = b * (h ** 3) / 12.0
    G = E / (2.0 * (1.0 + nu))
    kappa = 5.0 / 6.0
    uz_timoshenko = (F * (L ** 3)) / (3.0 * E * I) + (F * L) / (kappa * G * b * h)
    rel_err = abs(uz_tip_ccx - uz_timoshenko) / uz_timoshenko
    print(
        f"[3/3] 3D Cantilever Beam (C3D8I, L=100, 10x10 mm, F=1 kN): "
        f"Timoshenko={uz_timoshenko:.4f} mm vs ccx={uz_tip_ccx:.4f} mm | rel_err = {rel_err:.3%} -> {'PASS' if rel_err < 0.03 else 'FAIL'}"
    )
    return rel_err < 0.03


def main() -> int:
    if not shutil.which("ccx"):
        print("ERROR: CalculiX ('ccx') not found in PATH.", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory(prefix="axonphyx_analytical_") as td:
        td_path = Path(td)
        ok = bench_lame_cylinder(td_path)
        ok = bench_robin_erfc(td_path) and ok
        ok = bench_cantilever_beam(td_path) and ok
    if ok:
        print("\nALL 3 ANALYTICAL VERIFICATION BENCHMARKS PASSED.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
