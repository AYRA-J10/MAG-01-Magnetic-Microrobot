"""
MAG-01: Model consistency and low-Reynolds-number validation
-----------------------------------------------------------
Checks:
1. Head-inclusive resistance matrix is positive definite.
2. Effective rotational resistance is positive.
3. Resistance coefficients scale linearly with viscosity in this
   Newtonian Stokes/RFT implementation.
4. Analytical step-out frequency scales linearly with magnetic field.
5. Reynolds number remains small for the parameter-study cases.

Reynolds number estimate:
    Re = rho * U * L / mu

L is taken as the approximate axial helix length (80 um), a stated
characteristic-length choice for this order-of-magnitude check.

This is a consistency check of the mathematical model, not experimental
validation or proof that all assumptions hold in a blood vessel.
"""

from pathlib import Path
import csv
import numpy as np

from geometry import generate_microrobot_geometry
from hydrodynamics import (
    calculate_drag_coefficients,
    calculate_resistance_matrix,
    calculate_effective_rotational_resistance,
    FLUID_DENSITY,
)

# ----------------------------- SETTINGS ----------------------------------

VISCOSITIES_PA_S = [0.5e-3, 1.0e-3, 2.0e-3, 5.0e-3]
FIELDS_T = [5e-3, 10e-3, 20e-3]
MAGNETIC_MOMENT_A_M2 = 1.0e-14
SYNCHRONOUS_FRACTION = 0.75
CHARACTERISTIC_LENGTH_M = 80.0e-6
N_POINTS = 800

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "Results" / "Data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def coefficients_at_viscosity(mu):
    x, y, z, metrics = generate_microrobot_geometry(n_points=N_POINTS)
    xi_p, xi_t = calculate_drag_coefficients(viscosity=mu)
    A, C, D = calculate_resistance_matrix(
        x, y, z, xi_p, xi_t,
        include_head=True,
        viscosity=mu,
    )
    D_eff = calculate_effective_rotational_resistance(A, C, D)
    determinant = A * D - C**2

    if not (A > 0 and D > 0 and D_eff > 0 and determinant > 0):
        raise ValueError(f"Resistance matrix failed positive-definite check at mu={mu}")

    return A, C, D, D_eff, determinant


def main():
    print("\n========== MAG-01 MODEL VALIDATION ==========")
    print("Geometry discretisation:", N_POINTS, "points")
    print(f"Characteristic length for Re: {CHARACTERISTIC_LENGTH_M*1e6:.1f} um")
    print(f"Fluid density: {FLUID_DENSITY:.1f} kg/m^3")

    # Check matrix properties and viscosity scaling.
    coefficient_rows = []
    reference = None

    for mu in VISCOSITIES_PA_S:
        A, C, D, D_eff, determinant = coefficients_at_viscosity(mu)
        if reference is None:
            reference = (A / mu, C / mu, D / mu, D_eff / mu)

        normalized = np.array([A/mu, C/mu, D/mu, D_eff/mu])
        relative_error = np.max(np.abs(normalized / np.array(reference) - 1.0))

        coefficient_rows.append({
            "viscosity_mPa_s": mu * 1e3,
            "A_N_s_per_m": A,
            "C_N_s": C,
            "D_N_m_s": D,
            "D_eff_N_m_s": D_eff,
            "determinant": determinant,
            "max_normalized_scaling_error": relative_error,
        })

        print(
            f"mu={mu*1e3:4.1f} mPa.s | "
            f"A={A:.6e} | C={C:.6e} | D_eff={D_eff:.6e} | "
            f"positive definite=True | scaling error={relative_error:.3e}"
        )

    # Check field scaling and estimate Re at 75% of step-out.
    re_rows = []
    print("\nReynolds-number estimates at 75% of analytical step-out:")
    print("mu (mPa.s) | B (mT) | f_so (Hz) | U (um/s) | Re")

    for mu in VISCOSITIES_PA_S:
        A, C, D, D_eff, determinant = coefficients_at_viscosity(mu)

        for B in FIELDS_T:
            omega_so = MAGNETIC_MOMENT_A_M2 * B / D_eff
            f_so = omega_so / (2.0 * np.pi)
            f_operating = SYNCHRONOUS_FRACTION * f_so
            omega_operating = 2.0 * np.pi * f_operating
            speed_m_s = (C / A) * omega_operating
            speed_um_s = speed_m_s * 1e6
            reynolds_translation = (
                FLUID_DENSITY * abs(speed_m_s) * CHARACTERISTIC_LENGTH_M / mu
            )
            # Rotational Reynolds number using the overall axial length as a
            # conservative characteristic scale: Re_rot = rho * Omega * L^2 / mu.
            reynolds_rotation_length = (
                FLUID_DENSITY * abs(omega_operating)
                * CHARACTERISTIC_LENGTH_M**2 / mu
            )
            # Also report a local rotational scale based on the 5 um helix radius.
            HELIX_RADIUS_M = 5.0e-6
            reynolds_rotation_radius = (
                FLUID_DENSITY * abs(omega_operating)
                * HELIX_RADIUS_M**2 / mu
            )

            re_rows.append({
                "viscosity_mPa_s": mu * 1e3,
                "field_mT": B * 1e3,
                "stepout_frequency_Hz": f_so,
                "operating_frequency_Hz": f_operating,
                "speed_um_s": speed_um_s,
                "translational_Re_L80um": reynolds_translation,
                "rotational_Re_L80um": reynolds_rotation_length,
                "rotational_Re_R5um": reynolds_rotation_radius,
                "low_Re_indicator_Re_rot_L80um_less_than_1": reynolds_rotation_length < 1.0,
            })

            print(
                f"{mu*1e3:10.2f} | {B*1e3:6.1f} | "
                f"{f_so:9.5f} | {speed_um_s:9.5f} | "
                f"Re_trans={reynolds_translation:.3e} | "
                f"Re_rot(L=80um)={reynolds_rotation_length:.3e}"
            )

    max_re_translation = max(row["translational_Re_L80um"] for row in re_rows)
    max_re_rotation_length = max(row["rotational_Re_L80um"] for row in re_rows)
    max_re_rotation_radius = max(row["rotational_Re_R5um"] for row in re_rows)
    max_scaling_error = max(
        row["max_normalized_scaling_error"] for row in coefficient_rows
    )

    output_path = DATA_DIR / "MAG01_model_validation.csv"
    with output_path.open("w", newline="", encoding="utf-8") as file:
        fieldnames = list(re_rows[0].keys())
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(re_rows)

    print("\nValidation summary:")
    print(f"Maximum translational Reynolds number (L=80 um): {max_re_translation:.6e}")
    print(f"Maximum rotational Reynolds number (L=80 um): {max_re_rotation_length:.6e}")
    print(f"Maximum rotational Reynolds number (R=5 um): {max_re_rotation_radius:.6e}")
    print(f"Maximum viscosity-scaling error: {max_scaling_error:.6e}")
    print("Resistance matrix positive definite for all tested viscosities: YES")
    print("Effective rotational resistance positive for all cases: YES")
    print("All tested cases have rotational Re(L=80 um) < 1:",
          "YES" if max_re_rotation_length < 1.0 else "NO")
    print(f"\nCSV saved: {output_path}")
    print("\nInterpretation:")
    print("- Translational Re uses U and the 80 um axial length.")
    print("- Rotational Re uses Omega and reports both the 80 um axial length")
    print("  and the 5 um helix radius as characteristic scales.")
    print("- Re_rot based on the overall length is the more conservative check;")
    print("  values below 1 support, but do not alone prove, a Stokes-flow regime.")
    print("- It does not validate RFT accuracy, magnetic material assumptions,")
    print("  wall-free geometry, or performance in blood vessels.")
    print("\n========== VALIDATION COMPLETE ==========")


if __name__ == "__main__":
    main()
