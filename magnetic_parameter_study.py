"""
MAG-01: Fluid-viscosity and magnetic-field parameter study
---------------------------------------------------------
Uses the project's head-inclusive RFT + spherical-head resistance model.

Sweeps:
- Dynamic viscosity: 0.5, 1, 2, 5 mPa.s (illustrative parameter values)
- Magnetic field: 5, 10, 20 mT
- Magnetic moment: fixed illustrative baseline, 1e-14 A.m^2

For each case, calculates:
- A, C, D and D_eff
- Analytical step-out frequency
- Synchronous swimming speed at 75% of step-out
- Whether a fixed 0.5 Hz field is below the predicted step-out threshold

Important:
This is a parametric study, not a claim that these values represent blood
or a validated fabricated microrobot. The fluid is modelled as unbounded,
Newtonian, and low-Reynolds-number. RFT and the centred spherical-head
approximation have known limitations.
"""

from pathlib import Path
import csv
import itertools

import numpy as np
import matplotlib.pyplot as plt

from geometry import generate_microrobot_geometry
from hydrodynamics import (
    calculate_drag_coefficients,
    calculate_resistance_matrix,
    calculate_effective_rotational_resistance,
)

# ----------------------------- PARAMETERS --------------------------------

VISCOSITIES_PA_S = [0.5e-3, 1.0e-3, 2.0e-3, 5.0e-3]
FIELDS_T = [5e-3, 10e-3, 20e-3]
MAGNETIC_MOMENT_A_M2 = 1.0e-14

# A common comparison frequency, independent of the step-out sweep.
FIXED_FIELD_FREQUENCY_HZ = 0.5

# Evaluate swimming speed at this fraction of step-out, safely below threshold.
SYNCHRONOUS_FRACTION = 0.75

N_POINTS = 800

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "Results" / "Data"
GRAPH_DIR = PROJECT_ROOT / "Results" / "Graphs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
GRAPH_DIR.mkdir(parents=True, exist_ok=True)


def get_coefficients(viscosity_pa_s):
    """Recalculate all resistance coefficients at the selected viscosity."""
    x_um, y_um, z_um, geometry_metrics = generate_microrobot_geometry(
        n_points=N_POINTS
    )

    xi_parallel, xi_perpendicular = calculate_drag_coefficients(
        viscosity=viscosity_pa_s
    )

    A, C, D = calculate_resistance_matrix(
        x_um,
        y_um,
        z_um,
        xi_parallel,
        xi_perpendicular,
        include_head=True,
        viscosity=viscosity_pa_s,
    )

    D_eff = calculate_effective_rotational_resistance(A, C, D)

    if not (A > 0 and D_eff > 0 and np.isfinite(C)):
        raise ValueError("Invalid hydrodynamic coefficients.")

    return A, C, D, D_eff


def calculate_case(viscosity, field):
    A, C, D, D_eff = get_coefficients(viscosity)

    stepout_omega = MAGNETIC_MOMENT_A_M2 * field / D_eff
    stepout_hz = stepout_omega / (2.0 * np.pi)

    # At a fixed fraction of step-out, the model remains synchronous.
    operating_frequency = SYNCHRONOUS_FRACTION * stepout_hz
    operating_omega = 2.0 * np.pi * operating_frequency
    speed_um_s = (C / A) * operating_omega * 1.0e6

    fixed_frequency_synchronous = FIXED_FIELD_FREQUENCY_HZ < stepout_hz
    if fixed_frequency_synchronous:
        fixed_speed_um_s = (
            (C / A) * 2.0 * np.pi * FIXED_FIELD_FREQUENCY_HZ * 1.0e6
        )
    else:
        # Do not invent a post-step-out value in this parameter table.
        fixed_speed_um_s = float("nan")

    return {
        "viscosity_mPa_s": viscosity * 1e3,
        "magnetic_field_mT": field * 1e3,
        "magnetic_moment_A_m2": MAGNETIC_MOMENT_A_M2,
        "A_N_s_per_m": A,
        "C_N_s": C,
        "D_N_m_s": D,
        "D_eff_N_m_s": D_eff,
        "stepout_frequency_Hz": stepout_hz,
        "frequency_at_75pct_stepout_Hz": operating_frequency,
        "speed_at_75pct_stepout_um_s": speed_um_s,
        "fixed_test_frequency_Hz": FIXED_FIELD_FREQUENCY_HZ,
        "fixed_test_is_synchronous": fixed_frequency_synchronous,
        "fixed_test_speed_um_s_if_synchronous": fixed_speed_um_s,
    }


def main():
    print("\n========== MAG-01 PARAMETER STUDY ==========")
    print("Fixed illustrative magnetic moment:",
          f"{MAGNETIC_MOMENT_A_M2:.3e} A.m^2")
    print("Viscosity and field sweeps are parametric assumptions,")
    print("not measured properties of blood or a fabricated device.\n")

    rows = []
    coefficient_cache = {}

    # Cache coefficients by viscosity: they do not depend on field strength.
    for viscosity in VISCOSITIES_PA_S:
        coefficient_cache[viscosity] = get_coefficients(viscosity)

    for viscosity, field in itertools.product(VISCOSITIES_PA_S, FIELDS_T):
        A, C, D, D_eff = coefficient_cache[viscosity]

        stepout_hz = (
            MAGNETIC_MOMENT_A_M2 * field / D_eff / (2.0 * np.pi)
        )
        operating_frequency = SYNCHRONOUS_FRACTION * stepout_hz
        speed_75 = (
            (C / A) * 2.0 * np.pi * operating_frequency * 1e6
        )

        fixed_sync = FIXED_FIELD_FREQUENCY_HZ < stepout_hz
        fixed_speed = (
            (C / A) * 2.0 * np.pi * FIXED_FIELD_FREQUENCY_HZ * 1e6
            if fixed_sync else float("nan")
        )

        rows.append({
            "viscosity_mPa_s": viscosity * 1e3,
            "magnetic_field_mT": field * 1e3,
            "magnetic_moment_A_m2": MAGNETIC_MOMENT_A_M2,
            "A_N_s_per_m": A,
            "C_N_s": C,
            "D_N_m_s": D,
            "D_eff_N_m_s": D_eff,
            "stepout_frequency_Hz": stepout_hz,
            "frequency_at_75pct_stepout_Hz": operating_frequency,
            "speed_at_75pct_stepout_um_s": speed_75,
            "fixed_test_frequency_Hz": FIXED_FIELD_FREQUENCY_HZ,
            "fixed_test_is_synchronous": fixed_sync,
            "fixed_test_speed_um_s_if_synchronous": fixed_speed,
        })

    csv_path = DATA_DIR / "MAG01_viscosity_field_parameter_study.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Plot step-out frequency vs viscosity, one curve per field.
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for field_mT in [f * 1e3 for f in FIELDS_T]:
        selected = [r for r in rows if r["magnetic_field_mT"] == field_mT]
        selected.sort(key=lambda r: r["viscosity_mPa_s"])
        ax.plot(
            [r["viscosity_mPa_s"] for r in selected],
            [r["stepout_frequency_Hz"] for r in selected],
            marker="o",
            label=f"{field_mT:g} mT",
        )
    ax.set_xlabel("Dynamic viscosity (mPa·s)")
    ax.set_ylabel("Theoretical step-out frequency (Hz)")
    ax.set_title("MAG-01: Viscosity and Magnetic Field Effects on Step-Out")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(title="Magnetic field")
    fig.tight_layout()
    stepout_graph = GRAPH_DIR / "MAG01_viscosity_field_stepout.png"
    fig.savefig(stepout_graph, dpi=300)
    plt.close(fig)

    # Plot predicted synchronous speed at 75% of each case's own step-out.
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for field_mT in [f * 1e3 for f in FIELDS_T]:
        selected = [r for r in rows if r["magnetic_field_mT"] == field_mT]
        selected.sort(key=lambda r: r["viscosity_mPa_s"])
        ax.plot(
            [r["viscosity_mPa_s"] for r in selected],
            [r["speed_at_75pct_stepout_um_s"] for r in selected],
            marker="o",
            label=f"{field_mT:g} mT",
        )
    ax.set_xlabel("Dynamic viscosity (mPa·s)")
    ax.set_ylabel("Predicted speed at 75% of step-out (µm/s)")
    ax.set_title("MAG-01: Synchronous Speed Across Parameter Sweep")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Magnetic field")
    fig.tight_layout()
    speed_graph = GRAPH_DIR / "MAG01_viscosity_field_speed.png"
    fig.savefig(speed_graph, dpi=300)
    plt.close(fig)

    print("Viscosity (mPa.s) | Field (mT) | Step-out (Hz) | Speed at 75% step-out (um/s)")
    for r in rows:
        print(
            f"{r['viscosity_mPa_s']:16.2f} |"
            f" {r['magnetic_field_mT']:10.1f} |"
            f" {r['stepout_frequency_Hz']:13.5f} |"
            f" {r['speed_at_75pct_stepout_um_s']:28.5f}"
        )

    print("\nFixed-frequency check:")
    print(f"Applied field frequency = {FIXED_FIELD_FREQUENCY_HZ:.2f} Hz")
    print("A fixed-frequency speed is reported only when the case is")
    print("predicted to remain synchronous; otherwise it is left blank.")

    print("\nSaved files:")
    print(f"CSV: {csv_path}")
    print(f"Step-out graph: {stepout_graph}")
    print(f"Speed graph: {speed_graph}")

    print("\nPhysical interpretation within this model:")
    print("- Increasing viscosity increases hydrodynamic resistance.")
    print("- At fixed magnetic moment and field, step-out frequency decreases.")
    print("- Increasing field strength increases available magnetic torque.")
    print("- At a fixed fraction of each case's step-out, predicted speed")
    print("  changes because the corresponding synchronous frequency changes.")
    print("- At a fixed synchronous field frequency, C/A is viscosity-independent")
    print("  in this linear Newtonian RFT/Stokes model.")

    print("\nLimitations: approximate RFT, centred spherical head, no vessel walls,")
    print("no head-filament interactions, no measured magnetic moment,")
    print("and no experimental validation.")
    print("\n========== PARAMETER STUDY COMPLETE ==========")


if __name__ == "__main__":
    main()
