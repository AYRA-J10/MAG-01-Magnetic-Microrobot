
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from geometry import generate_microrobot_geometry

from hydrodynamics import (
    calculate_drag_coefficients,
    calculate_resistance_matrix,
)


# ============================================================
# MAG-01: HELICAL MICROROBOT LOCOMOTION
# Force-free swimming using Resistive Force Theory (RFT)
# ============================================================


# ------------------------------------------------------------
# 1. SIMULATION SETTINGS
# ------------------------------------------------------------

N_POINTS = 800

# Rotation frequencies in Hz.
# These are illustrative input values, not magnetic limits.
FREQUENCIES_HZ = np.linspace(0.0, 10.0, 21)


# ------------------------------------------------------------
# 2. CALCULATE HYDRODYNAMIC COEFFICIENTS
# ------------------------------------------------------------

def get_hydrodynamic_coefficients():

    x_um, y_um, z_um, metrics = (
        generate_microrobot_geometry(n_points=N_POINTS)
    )

    xi_parallel, xi_perpendicular = (
        calculate_drag_coefficients()
    )

    A, C, D = calculate_resistance_matrix(
        x_um,
        y_um,
        z_um,
        xi_parallel,
        xi_perpendicular,
    )

    if A <= 0:
        raise ValueError("Translation resistance A must be positive.")

    if C <= 0:
        raise ValueError(
            "Coupling coefficient C is not positive for this "
            "orientation and sign convention. Check helix handedness."
        )

    return A, C, D


# ------------------------------------------------------------
# 3. CALCULATE SWIMMING SPEED
# ------------------------------------------------------------

def calculate_swimming_speed(
    frequency_hz,
    A,
    C,
):
    """
    Calculate force-free axial swimming speed.

    Omega = 2*pi*f

    U = (C/A)*Omega

    Returns:
        angular_velocity_rad_s : rad/s
        speed_m_s              : m/s
        speed_um_s             : micrometres/s
    """

    if frequency_hz < 0:
        raise ValueError("Frequency cannot be negative.")

    omega = 2.0 * np.pi * frequency_hz

    speed_m_s = (C / A) * omega

    speed_um_s = speed_m_s * 1.0e6

    return omega, speed_m_s, speed_um_s


# ------------------------------------------------------------
# 4. RUN FREQUENCY SWEEP
# ------------------------------------------------------------

def run_locomotion_simulation():

    A, C, D = get_hydrodynamic_coefficients()

    results = []

    for frequency in FREQUENCIES_HZ:

        omega, speed_m_s, speed_um_s = (
            calculate_swimming_speed(
                frequency,
                A,
                C,
            )
        )

        results.append({
            "frequency_Hz": frequency,
            "angular_velocity_rad_s": omega,
            "swimming_speed_m_s": speed_m_s,
            "swimming_speed_um_s": speed_um_s,
        })

    df = pd.DataFrame(results)

    return df, A, C, D


# ------------------------------------------------------------
# 5. DISPLAY RESULTS
# ------------------------------------------------------------

def display_results(df, A, C, D):

    print("\n========== MAG-01 LOCOMOTION MODEL ==========")

    print("\nHydrodynamic coefficients:")
    print(f"A = {A:.6e} N.s/m")
    print(f"C = {C:.6e} N.s")
    print(f"D = {D:.6e} N.m.s")

    print("\nSwimming speed equation:")
    print("U = (C/A) * Omega")
    print("Omega = 2*pi*f")

    print("\nFrequency sweep results:")
    print(df.to_string(
        index=False,
        formatters={
            "frequency_Hz": "{:.2f}".format,
            "angular_velocity_rad_s": "{:.4f}".format,
            "swimming_speed_m_s": "{:.6e}".format,
            "swimming_speed_um_s": "{:.6f}".format,
        }
    ))

    print("\nBaseline speed per Hz:")
    print(f"{(C / A) * 2.0 * np.pi * 1.0e6:.6f} um/s per Hz")

    print("\nMaximum modelled speed in this sweep:")
    print(f"{df['swimming_speed_um_s'].max():.6f} um/s")


# ------------------------------------------------------------
# 6. PLOT SWIMMING SPEED
# ------------------------------------------------------------

def plot_locomotion(df, save_path):

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        df["frequency_Hz"],
        df["swimming_speed_um_s"],
        marker="o",
        linewidth=2,
        markersize=4,
        label="Predicted swimming speed",
    )

    ax.set_xlabel("Rotation frequency (Hz)")
    ax.set_ylabel("Swimming speed (um/s)")
    ax.set_title("MAG-01: Swimming Speed vs Rotation Frequency")

    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.tight_layout()

    save_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    plt.savefig(save_path, dpi=300)
    plt.show()


# ------------------------------------------------------------
# 7. SAVE NUMERICAL DATA
# ------------------------------------------------------------

def save_results(df, output_path):

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        output_path,
        index=False,
    )

    print(f"\nCSV saved to: {output_path}")


# ------------------------------------------------------------
# 8. MAIN
# ------------------------------------------------------------

if __name__ == "__main__":

    df, A, C, D = run_locomotion_simulation()

    display_results(df, A, C, D)

    project_folder = Path(__file__).resolve().parent.parent

    graph_path = (
        project_folder
        / "Results"
        / "Graphs"
        / "MAG01_locomotion_frequency_sweep.png"
    )

    csv_path = (
        project_folder
        / "Results"
        / "Data"
        / "MAG01_locomotion_results.csv"
    )

    plot_locomotion(df, graph_path)

    save_results(df, csv_path)

    print("\nMAG-01 locomotion simulation completed.")
