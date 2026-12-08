"""
MAG-01: Dynamic magnetic phase-lag simulation
---------------------------------------------
Simulates the phase difference between a rotating magnetic field and a
magnetically actuated helical microrobot using a simplified overdamped model.

Model:
    d(delta)/dt = omega_field - (m * B / D_eff) * sin(delta)
    omega_body = omega_field - d(delta)/dt
    U = (C / A) * omega_body

Assumptions:
- Rigid-body rotation of the helix/head assembly.
- Overdamped rotational dynamics.
- Constant magnetic moment and uniform rotating magnetic field.
- Head-inclusive hydrodynamic coefficients from hydrodynamics.py.
- Unbounded Newtonian fluid; approximate RFT hydrodynamics.
- No wall effects, Brownian noise, magnetic hysteresis, or fabrication effects.

This is a computational model, not experimental validation.
"""

from pathlib import Path
import csv
import math

import numpy as np
import matplotlib.pyplot as plt

from geometry import generate_microrobot_geometry
from hydrodynamics import (
    calculate_drag_coefficients,
    calculate_resistance_matrix,
    calculate_effective_rotational_resistance,
)

# ----------------------------- USER SETTINGS -----------------------------

# Illustrative baseline only; not a measured magnetic-head property.
MAGNETIC_MOMENT = 1.0e-14       # A.m^2
MAGNETIC_FIELD = 10.0e-3        # T (10 mT)

# Test field frequencies below, near, and above the analytical step-out.
FREQUENCY_RATIOS = [0.25, 0.75, 0.95, 1.00, 1.05, 1.25, 2.00]

# Numerical integration settings.
SAMPLES_PER_FIELD_CYCLE = 300
TOTAL_FIELD_CYCLES = 30

# Output paths relative to this script's project folder.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "Results" / "Data"
GRAPH_DIR = PROJECT_ROOT / "Results" / "Graphs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
GRAPH_DIR.mkdir(parents=True, exist_ok=True)


# ----------------------- HYDRODYNAMIC COEFFICIENTS -----------------------

def get_head_inclusive_coefficients():
    """Calculate A, C, D and D_eff using the project's existing modules."""
    x_um, y_um, z_um, geometry_metrics = generate_microrobot_geometry()

    xi_parallel, xi_perpendicular = calculate_drag_coefficients()

    A, C, D = calculate_resistance_matrix(
        x_um, y_um, z_um,
        xi_parallel,
        xi_perpendicular,
        include_head=True,
    )
    D_eff = calculate_effective_rotational_resistance(A, C, D)

    if not all(np.isfinite(v) for v in (A, C, D, D_eff)):
        raise ValueError("Hydrodynamic model returned a non-finite coefficient.")
    if A <= 0 or D_eff <= 0:
        raise ValueError("A and D_eff must be positive for this model.")

    return A, C, D, D_eff


# -------------------------- DYNAMIC SIMULATION ---------------------------

def simulate_phase_lag(field_frequency_hz, moment, field_t, D_eff):
    """
    Integrate phase lag using RK4.

    delta is unwrapped (not restricted to 0..2*pi), allowing phase slips
    above step-out to be represented continuously.
    """
    omega_field = 2.0 * math.pi * field_frequency_hz
    max_body_rate = moment * field_t / D_eff

    if field_frequency_hz <= 0:
        raise ValueError("Field frequency must be positive.")

    dt = 1.0 / (field_frequency_hz * SAMPLES_PER_FIELD_CYCLE)
    total_time = TOTAL_FIELD_CYCLES / field_frequency_hz
    steps = int(round(total_time / dt)) + 1
    time = np.linspace(0.0, total_time, steps)
    dt = time[1] - time[0]

    delta = np.zeros(steps, dtype=float)

    def derivative(value):
        return omega_field - max_body_rate * math.sin(value)

    for i in range(steps - 1):
        y = delta[i]
        k1 = derivative(y)
        k2 = derivative(y + 0.5 * dt * k1)
        k3 = derivative(y + 0.5 * dt * k2)
        k4 = derivative(y + dt * k3)
        delta[i + 1] = y + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

    field_angle = omega_field * time
    body_angle = field_angle - delta

    # Differentiate body angle numerically; use this for the actual simulated
    # mean rotation rate rather than assuming perfect synchronisation.
    body_rate = np.gradient(body_angle, time)
    swimming_speed_um_s = (C_COUPLING / A_TRANSLATION) * body_rate * 1.0e6

    # Discard initial transient when estimating mean behaviour.
    start = int(0.5 * len(time))
    mean_body_rate = float(np.mean(body_rate[start:]))
    mean_speed = float(np.mean(swimming_speed_um_s[start:]))

    return {
        "time": time,
        "delta": delta,
        "field_angle": field_angle,
        "body_angle": body_angle,
        "body_rate": body_rate,
        "speed": swimming_speed_um_s,
        "mean_body_rate": mean_body_rate,
        "mean_speed": mean_speed,
        "max_body_rate": max_body_rate,
    }


def main():
    global A_TRANSLATION, C_COUPLING

    A, C, D, D_eff = get_head_inclusive_coefficients()
    A_TRANSLATION = A
    C_COUPLING = C

    analytical_stepout_omega = MAGNETIC_MOMENT * MAGNETIC_FIELD / D_eff
    analytical_stepout_hz = analytical_stepout_omega / (2.0 * math.pi)

    print("\n========== MAG-01 DYNAMIC PHASE-LAG SIMULATION ==========")
    print("Head-inclusive hydrodynamic coefficients:")
    print(f"A     = {A:.6e} N.s/m")
    print(f"C     = {C:.6e} N.s")
    print(f"D     = {D:.6e} N.m.s")
    print(f"D_eff = {D_eff:.6e} N.m.s")
    print("\nIllustrative magnetic inputs:")
    print(f"Magnetic moment = {MAGNETIC_MOMENT:.6e} A.m^2")
    print(f"Magnetic field  = {MAGNETIC_FIELD*1e3:.3f} mT")
    print(f"Analytical step-out frequency = {analytical_stepout_hz:.6f} Hz")

    rows = []
    simulations = []

    print("\nFrequency response:")
    print("Ratio   Field (Hz)   Mean body (Hz)   Mean speed (um/s)   Regime")
    for ratio in FREQUENCY_RATIOS:
        f_field = ratio * analytical_stepout_hz
        result = simulate_phase_lag(f_field, MAGNETIC_MOMENT,
                                    MAGNETIC_FIELD, D_eff)

        mean_body_hz = result["mean_body_rate"] / (2.0 * math.pi)
        regime = "synchronous" if ratio < 1.0 else (
            "threshold" if math.isclose(ratio, 1.0) else "asynchronous"
        )

        rows.append({
            "frequency_ratio_to_stepout": ratio,
            "field_frequency_hz": f_field,
            "analytical_stepout_hz": analytical_stepout_hz,
            "mean_body_rotation_hz": mean_body_hz,
            "mean_swimming_speed_um_s": result["mean_speed"],
            "regime": regime,
        })
        simulations.append((ratio, f_field, result))

        print(f"{ratio:5.2f}   {f_field:10.5f}   {mean_body_hz:14.5f}"
              f"   {result['mean_speed']:17.5f}   {regime}")

    # Save summary table.
    csv_path = DATA_DIR / "MAG01_dynamic_phase_lag_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Plot phase lag over time for representative below/at/above cases.
    selected_ratios = [0.75, 1.00, 1.25, 2.00]
    fig, ax = plt.subplots(figsize=(10, 6))
    for ratio, f_field, result in simulations:
        if ratio in selected_ratios:
            ax.plot(result["time"], result["delta"],
                    label=f"{ratio:.2f} × step-out ({f_field:.2f} Hz)")
    ax.set_title("MAG-01: Dynamic Magnetic Phase Lag")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Unwrapped phase lag (rad)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    phase_path = GRAPH_DIR / "MAG01_dynamic_phase_lag.png"
    fig.savefig(phase_path, dpi=300)
    plt.close(fig)

    # Plot mean body rotation against applied field rotation.
    field_values = [r["field_frequency_hz"] for r in rows]
    body_values = [r["mean_body_rotation_hz"] for r in rows]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(field_values, field_values, "--", label="Perfect synchronisation")
    ax.plot(field_values, body_values, "o-", label="Simulated mean body rotation")
    ax.axvline(analytical_stepout_hz, linestyle=":", 
               label="Analytical step-out")
    ax.set_title("MAG-01: Magnetic Step-Out Response")
    ax.set_xlabel("Applied field frequency (Hz)")
    ax.set_ylabel("Mean body rotation frequency (Hz)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    response_path = GRAPH_DIR / "MAG01_stepout_response.png"
    fig.savefig(response_path, dpi=300)
    plt.close(fig)

    print("\nSaved files:")
    print(f"CSV: {csv_path}")
    print(f"Phase-lag graph: {phase_path}")
    print(f"Step-out response graph: {response_path}")
    print("\nInterpretation:")
    print("- Below step-out, phase lag should settle to a stable value.")
    print("- At the threshold, the stable phase approaches 90 degrees.")
    print("- Above step-out, phase lag should drift through repeated phase slips.")
    print("- Mean body rotation and swimming speed are computed from the simulated")
    print("  body angle; they are not assumed to equal the field rotation above step-out.")
    print("\nModel limitations: simplified overdamped phase dynamics and RFT;")
    print("no experimental validation, vessel walls, Brownian noise, or")
    print("measured magnetic-head properties.")
    print("\n========== SIMULATION COMPLETE ==========")


if __name__ == "__main__":
    main()
