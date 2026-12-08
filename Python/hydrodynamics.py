import numpy as np

from geometry import (
    generate_microrobot_geometry,
    WIRE_RADIUS_UM,
    PITCH_UM,
    HELIX_RADIUS_UM,
    HEAD_RADIUS_UM,
)

# MAG-01 hydrodynamics: filament RFT + spherical-head Stokes drag.
# SI units throughout. The head is assumed rigidly attached, with its
# centre on the helix rotation axis. Wall effects and head/filament
# hydrodynamic interactions are not included.

FLUID_VISCOSITY = 1.0e-3       # Pa.s
FLUID_DENSITY = 1000.0         # kg/m^3 (reported; not used in Stokes RFT)
FILAMENT_RADIUS = WIRE_RADIUS_UM * 1.0e-6
HELIX_PITCH = PITCH_UM * 1.0e-6
HEAD_RADIUS = HEAD_RADIUS_UM * 1.0e-6


def calculate_drag_coefficients(
    viscosity=FLUID_VISCOSITY,
    pitch=HELIX_PITCH,
    filament_radius=FILAMENT_RADIUS,
):
    """Return approximate local RFT coefficients (N.s/m^2)."""
    if viscosity <= 0 or pitch <= 0 or filament_radius <= 0:
        raise ValueError("Viscosity, pitch and filament radius must be positive.")

    helix_radius = HELIX_RADIUS_UM * 1.0e-6
    characteristic_length = np.sqrt((2.0 * np.pi * helix_radius)**2 + pitch**2)
    ratio = 0.18 * characteristic_length / filament_radius
    if ratio <= 1.0:
        raise ValueError("Invalid RFT parameters: logarithm argument must exceed 1.")

    logarithm = np.log(ratio)
    xi_parallel = 2.0 * np.pi * viscosity / logarithm
    xi_perpendicular = 4.0 * np.pi * viscosity / (logarithm + 0.5)
    return xi_parallel, xi_perpendicular


def calculate_resistance_matrix(
    x_um,
    y_um,
    z_um,
    xi_parallel,
    xi_perpendicular,
    include_head=True,
    head_radius=HEAD_RADIUS,
    viscosity=FLUID_VISCOSITY,
):
    """Return A, C, D for [F,T]^T = [[A,-C],[-C,D]] [U,Omega]^T.

    The filament contribution is integrated using RFT. If include_head=True,
    a sphere centred on the rotation axis adds Stokes translational drag
    6*pi*mu*r to A and rotational drag 8*pi*mu*r^3 to D. Its axial
    translation/rotation cross-term is zero under this centred-sphere model.
    """
    points = np.column_stack((x_um, y_um, z_um)).astype(float) * 1.0e-6
    if len(points) < 2 or not np.all(np.isfinite(points)):
        raise ValueError("Geometry must contain at least two finite points.")
    if xi_parallel <= 0 or xi_perpendicular <= 0:
        raise ValueError("Local drag coefficients must be positive.")

    dr = np.diff(points, axis=0)
    ds = np.linalg.norm(dr, axis=1)
    if np.any(ds <= 0):
        raise ValueError("Geometry contains a zero-length segment.")

    tangent = dr / ds[:, None]
    midpoint = (points[:-1] + points[1:]) / 2.0

    q_translation = np.zeros_like(midpoint)
    q_translation[:, 2] = 1.0
    q_rotation = np.column_stack((-midpoint[:, 1], midpoint[:, 0], np.zeros(len(midpoint))))

    delta_xi = xi_parallel - xi_perpendicular
    t_dot_translation = np.sum(tangent * q_translation, axis=1)
    t_dot_rotation = np.sum(tangent * q_rotation, axis=1)

    translation_term = (
        xi_perpendicular * np.sum(q_translation**2, axis=1)
        + delta_xi * t_dot_translation**2
    )
    A_filament = np.sum(translation_term * ds)

    cross_term = (
        xi_perpendicular * np.sum(q_translation * q_rotation, axis=1)
        + delta_xi * t_dot_translation * t_dot_rotation
    )
    M12 = np.sum(cross_term * ds)

    rotation_term = (
        xi_perpendicular * np.sum(q_rotation**2, axis=1)
        + delta_xi * t_dot_rotation**2
    )
    D_filament = np.sum(rotation_term * ds)

    # Preserve the existing sign convention used by locomotion.py.
    C = -M12
    A = A_filament
    D = D_filament

    if include_head:
        if head_radius <= 0 or viscosity <= 0:
            raise ValueError("Head radius and viscosity must be positive.")
        A_head = 6.0 * np.pi * viscosity * head_radius
        D_head = 8.0 * np.pi * viscosity * head_radius**3
        A += A_head
        D += D_head

    return A, C, D


def calculate_effective_rotational_resistance(A, C, D):
    if A <= 0:
        raise ValueError("A must be positive.")
    D_eff = D - C**2 / A
    if D_eff <= 0:
        raise ValueError("Non-positive effective rotational resistance; check model and geometry.")
    return D_eff


def test_numerical_convergence():
    print("\n========== RFT + HEAD DRAG CONVERGENCE TEST ==========")
    xi_parallel, xi_perpendicular = calculate_drag_coefficients()
    for n in [200, 400, 800, 1600, 3200]:
        x_um, y_um, z_um, _ = generate_microrobot_geometry(n_points=n)
        A, C, D = calculate_resistance_matrix(
            x_um, y_um, z_um, xi_parallel, xi_perpendicular, include_head=True
        )
        D_eff = calculate_effective_rotational_resistance(A, C, D)
        print(f"N={n:4d} | A={A:.6e} | C={C:.6e} | D={D:.6e} | D_eff={D_eff:.6e}")


def run_hydrodynamic_model():
    x_um, y_um, z_um, geometry_metrics = generate_microrobot_geometry()
    xi_parallel, xi_perpendicular = calculate_drag_coefficients()

    A_fil, C_fil, D_fil = calculate_resistance_matrix(
        x_um, y_um, z_um, xi_parallel, xi_perpendicular, include_head=False
    )
    A, C, D = calculate_resistance_matrix(
        x_um, y_um, z_um, xi_parallel, xi_perpendicular, include_head=True
    )
    D_eff = calculate_effective_rotational_resistance(A, C, D)
    determinant = A * D - C**2
    if determinant <= 0:
        raise ValueError("Resistance matrix is not positive definite.")

    A_head = 6.0 * np.pi * FLUID_VISCOSITY * HEAD_RADIUS
    D_head = 8.0 * np.pi * FLUID_VISCOSITY * HEAD_RADIUS**3

    print("\n========== MAG-01 HYDRODYNAMIC MODEL ==========")
    print(f"Fluid viscosity: {FLUID_VISCOSITY:.4e} Pa.s")
    print(f"xi_parallel:     {xi_parallel:.6e} N.s/m^2")
    print(f"xi_perpendicular:{xi_perpendicular:.6e} N.s/m^2")
    print("\nFilament-only coefficients:")
    print(f"A_filament = {A_fil:.6e} N.s/m")
    print(f"C_filament = {C_fil:.6e} N.s")
    print(f"D_filament = {D_fil:.6e} N.m.s")
    print("\nSpherical head contributions:")
    print(f"A_head = {A_head:.6e} N.s/m")
    print(f"D_head = {D_head:.6e} N.m.s")
    print("\nHead-inclusive coefficients:")
    print(f"A = {A:.6e} N.s/m")
    print(f"C = {C:.6e} N.s")
    print(f"D = {D:.6e} N.m.s")
    print(f"D_eff = {D_eff:.6e} N.m.s")
    print(f"det(A*D-C^2) = {determinant:.6e}")
    print(f"Positive definite: {A > 0 and D > 0 and determinant > 0}")
    print("\nNote: head/filament hydrodynamic interactions and vessel walls are omitted.")
    print("RFT is approximate; the filament is not highly slender for this geometry.")
    return A, C, D, D_eff


if __name__ == "__main__":
    test_numerical_convergence()
    run_hydrodynamic_model()
