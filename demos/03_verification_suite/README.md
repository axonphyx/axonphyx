# Verification Suite — Analytical, 2-Body Contact, and Elastoplasticity

This directory contains **5 standalone finite element decks (`.inp`)** and the corresponding **live AXONPHYX solver output arrays (`*_axonphyx.json`)** generated on identical meshes, boundary conditions, loads, and constitutive parameters.

Every case is independently verified against closed-form theory and CalculiX 2.21 (`ccx`) via:

```bash
python3 scripts/verify_analytical_benchmarks.py
```

## Summary of Live AXONPHYX Verification Results

| # | Benchmark | AXONPHYX Solver Path | Reference | Verified Error | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **01** | **Thick-Walled Lamé Cylinder** (`C3D8`, `316L`, R<sub>i</sub> = 20 mm, R<sub>o</sub> = 40 mm, p<sub>i</sub> = 100 MPa) | Direct 3-level AMG PCG (`R_PDE = 6.81 × 10⁻⁶`) | Exact plane-strain Lamé + `ccx 2.21` | `rel_L2(u_r)` = **`0.168%`** vs. Exact, **`0.000%`** vs. `ccx` | **PASS** |
| **02** | **1D Semi-Infinite Transient Robin Conduction** (`C3D8`, `316L`, h = 6,500 W/m²·K, T<sub>∞</sub> = 355 K, t = 4.0 s) | Direct Scalar AMG Implicit Euler (`R_PDE = 1.54 × 10⁻¹⁰`) | Carslaw & Jaeger exact `erfc` + `ccx 2.21` | `rel_L2(T − T₀)` = **`0.430%`** vs. Exact (`336.86` vs. `336.94 K`), **`0.000%`** vs. `ccx` | **PASS** |
| **03** | **3D Cantilever Beam in Bending** (`C3D10` quadratic, `825` nodes, `Ti-6Al-4V`, L = 100 mm, 10×10 mm, F = 1 kN) | Direct 3-level AMG PCG `C3D10` (`R_PDE = 8.58 × 10⁻⁵`) | Timoshenko theory + `ccx 2.21` `C3D10` | Tip deflection = **`1.688%`** vs. Timoshenko (`3.4834` vs. `3.5432 mm`), **`0.000%`** L2 vs. `ccx` | **PASS** |
| **04** | **2-Body Non-Conforming Frictional Shrink-Fit Contact** (`C3D8`, liner `5×16×5` vs. jacket `6×21×7`, δ<sub>fit</sub> = 0.04 mm, μ = 0.15, p<sub>in</sub> = 100 MPa) | **3D Dual-Mortar Augmented Lagrangian** (`R_PDE = 4.04 × 10⁻³`, max normal gap `< 10⁻³ mm`) | Exact 2-body Lamé + `ccx 2.21 *CONTACT PAIR, TYPE=SURFACE TO SURFACE` | Contact pressure p<sub>c</sub> = **`82.70 MPa`** vs. `83.64 MPa` Lamé (**`1.13%`**) and `82.46 MPa` `ccx` (**`0.29%`**); radial σ<sub>rr</sub> **`0.47%`** vs. Lamé (`1.88%` vs. `ccx`), hoop σ<sub>θθ</sub> **`2.82%`** vs. Lamé (`4.74%` vs. `ccx`), `L2(u)` = **`3.42%`** | **PASS** |
| **05** | **Elastoplastic Thick-Walled Cylinder** (`C3D8`, `316L` `*PLASTIC` Voce: σ<sub>y0</sub> = 290 MPa, Q = 480 MPa, b = 5.2, p<sub>i</sub> = 240 MPa) | **3D J2 Voce Newton-AMG** (`R_PDE = 3.89 × 10⁻⁴`, 100% wall yielded: `192/192` elems) | `ccx 2.21 *PLASTIC` isotropic Voce table | `L2(u)` = **`0.335%`** (`0.16840` vs. `0.16760 mm`), `L2(σ_vm)` = **`0.047%`** (`308.77` vs. `308.58 MPa`), **`L2(PEEQ)` = `0.354%`** (`0.00773` vs. `0.00770`) | **PASS** |

## Scope Notes

- **Elastoplasticity vs. Ductile Damage:** Benchmark 05 exercises real J2 isotropic Voce elastoplasticity (`PEEQ_max = 0.77%`, `192/192` elements yielded, `p_i = 240 MPa` ≈ `1.91 ×` initial yield pressure) with `< 0.4%` L2 parity across `u`, `σ_vm`, and `PEEQ` against CalculiX 2.21 `*PLASTIC`. Ductile crack-band softening (`D > 0`) is not natively supported by CalculiX 2.21 without a custom UMAT and is therefore verified separately by internal energy-release and mesh-objectivity gates rather than `ccx` cross-checks.
- **2-Body Contact vs. Monolithic CAD Benchmarks:** Benchmark 04 validates AXONPHYX's genuine 3D non-conforming Dual-Mortar Augmented Lagrangian frictional contact solver directly against CalculiX `*CONTACT PAIR, TYPE=SURFACE TO SURFACE`. Benchmarks 01 and 02 use single-body monolithic STEP meshes where contact pressures are post-processed using an analytical interference-fit estimator (clearly separated and labeled as such).
