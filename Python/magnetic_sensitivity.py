from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from geometry import generate_microrobot_geometry
from hydrodynamics import (
    calculate_drag_coefficients,
    calculate_resistance_matrix,
    calculate_effective_rotational_resistance,
    FLUID_VISCOSITY,
    HEAD_RADIUS,
)

# ============================================================
# MAG-01: HEAD-INCLUSIVE MAGNETIC SENSITIVITY ANALYSIS
# Uses the corrected hydrodynamics.py model.
# All calculations use SI units internally.
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "Results" / "Data"
GRAPH_DIR = PROJECT_DIR / "Results" / "Graphs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
GRAPH_DIR.mkdir(parents=True, exist_ok=True)

N_POINTS = 800

# Sensitivity range: illustrative values, not measured properties.
MAGNETIC_MOMENTS = np.logspace(-14, -10, 81)  # A.m^2
FIELDS_MT = [1, 5, 10, 20, 30]

# Idealised reference calculation for a 5 um spherical NdFeB inclusion.
# The 0.9 T remanence is a literature-derived candidate input that must
# be verified against the exact particle grade and fabrication process.
PARTICLE_DIAMETER_UM = 5.0
PARTICLE_REMANENCE_T = 0.9
MU_0 = 4.0 * np.pi * 1e-7


def get_head_inclusive_coefficients():
    x_um, y_um, z_um, _ = generate_microrobot_geometry(n_points=N_POINTS)
    xi_parallel, xi_perpendicular = calculate_drag_coefficients()

    A, C, D = calculate_resistance_matrix(
        x_um,
        y_um,
        z_um,
        xi_parallel,
        xi_perpendicular,
        include_head=True,
        head_radius=HEAD_RADIUS,
        viscosity=FLUID_VISCOSITY,
    )
    D_eff = calculate_effective_rotational_resistance(A, C, D)

    determinant = A * D - C**2
    if determinant <= 0:
        raise ValueError("Resistance matrix is not positive definite.")

    return A, C, D, D_eff


def calculate_ideal_particle_reference():
    radius_m = (PARTICLE_DIAMETER_UM * 1e-6) / 2.0
    volume_m3 = (4.0 / 3.0) * np.pi * radius_m**3
    remanent_magnetisation_A_m = PARTICLE_REMANENCE_T / MU_0
    moment_A_m2 = remanent_magnetisation_A_m * volume_m3
    return volume_m3, remanent_magnetisation_A_m, moment_A_m2


def main():
    A, C, D, D_eff = get_head_inclusive_coefficients()
    particle_volume, particle_Mr, ideal_moment = calculate_ideal_particle_reference()

    records = []
    for moment in MAGNETIC_MOMENTS:
        for field_mT in FIELDS_MT:
            field_T = field_mT * 1e-3
            max_torque = moment * field_T
            omega_so = max_torque / D_eff
            f_so = omega_so / (2.0 * np.pi)

            # Synchronous swimming speed at the theoretical step-out threshold.
            speed_m_s = (C / A) * omega_so

            records.append({
                "magnetic_moment_A_m2": moment,
                "field_mT": field_mT,
                "maximum_magnetic_torque_N_m": max_torque,
                "stepout_angular_velocity_rad_s": omega_so,
                "stepout_frequency_Hz": f_so,
                "threshold_synchronous_speed_um_s": speed_m_s * 1e6,
            })

    df = pd.DataFrame(records)
    csv_path = DATA_DIR / "MAG01_magnetic_sensitivity_head_inclusive.csv"
    df.to_csv(csv_path, index=False)

    print("\n========== MAG-01 HEAD-INCLUSIVE MAGNETIC SENSITIVITY ==========")
    print("\nHydrodynamic coefficients (head included):")
    print(f"A     = {A:.6e} N.s/m")
    print(f"C     = {C:.6e} N.s")
    print(f"D     = {D:.6e} N.m.s")
    print(f"D_eff = {D_eff:.6e} N.m.s")

    print("\nIdealised 5 um particle reference (NOT a measured head property):")
    print(f"Particle volume = {particle_volume:.6e} m^3")
    print(f"Assumed remanence = {PARTICLE_REMANENCE_T:.3f} T")
    print(f"Equivalent remanent magnetisation = {particle_Mr:.6e} A/m")
    print(f"Ideal moment = {ideal_moment:.6e} A.m^2")

    print("\nStep-out frequency at 10 mT:")
    at_10mT = df[df["field_mT"] == 10]
    sample_indices = [0, 20, 40, 60, 80]
    for _, row in at_10mT.iloc[sample_indices].iterrows():
        print(
            f"m = {row['magnetic_moment_A_m2']:.3e} A.m^2"
            f" -> f_so = {row['stepout_frequency_Hz']:.6f} Hz"
        )

    ideal_frequency = ideal_moment * 0.010 / D_eff / (2.0 * np.pi)
    print(f"\nIdealised 5 um reference at 10 mT: {ideal_frequency:.6f} Hz")
    print("\nInterpretation:")
    print("- f_so scales linearly with magnetic moment and field in this model.")
    print("- The ideal particle reference assumes full remanence and suitable alignment.")
    print("- It is not a verified fabricated-head moment or an operating-frequency claim.")
    print(f"\nCSV saved: {csv_path}")

    plt.figure(figsize=(9, 6))
    for field_mT in FIELDS_MT:
        subset = df[df["field_mT"] == field_mT]
        plt.plot(
            subset["magnetic_moment_A_m2"],
            subset["stepout_frequency_Hz"],
            label=f"{field_mT} mT",
        )

    plt.axvline(
        ideal_moment,
        linestyle="--",
        label="Idealised 5 um particle reference",
    )
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Magnetic moment (A.m^2)")
    plt.ylabel("Theoretical step-out frequency (Hz)")
    plt.title("MAG-01: Head-Inclusive Magnetic Moment Sensitivity")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()

    graph_path = GRAPH_DIR / "MAG01_magnetic_moment_sensitivity_head_inclusive.png"
    plt.savefig(graph_path, dpi=300)
    plt.show()
    print(f"Graph saved: {graph_path}")
    print("\n========== ANALYSIS COMPLETE ==========\n")


if __name__ == "__main__":
    main()
