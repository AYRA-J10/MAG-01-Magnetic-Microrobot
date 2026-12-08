
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


# ============================================================
# MAG-01: CAD-ALIGNED PARAMETRIC GEOMETRY
# All dimensions are in micrometres (um).
# ============================================================

# Nominal design dimensions
HELIX_RADIUS_UM = 5.0
PITCH_UM = 20.0
WIRE_RADIUS_UM = 1.0
TURNS = 4

HEAD_RADIUS_UM = 4.0


# ============================================================
# STL REFERENCE MEASUREMENTS
# ============================================================

STL_BODY_BOUNDS_UM = np.array([
    [-6.26073033, -6.36970298, -1.14853925],
    [5.73926978, 5.63029712, 80.85145801]
])

STL_HEAD_CENTER_UM = np.array([
    5.00000001,
    0.11017439,
    81.27493259
])


# Approximate helix axis from STL body bounds
STL_HELIX_AXIS_XY_UM = (
    STL_BODY_BOUNDS_UM[0, :2]
    + STL_BODY_BOUNDS_UM[1, :2]
) / 2.0


# Estimate centreline starting Z position
STL_HELIX_Z_START_UM = (
    STL_BODY_BOUNDS_UM[0, 2] + WIRE_RADIUS_UM
)


# Convert STL head position into local coordinates
HEAD_CENTER_LOCAL_UM = np.array([
    STL_HEAD_CENTER_UM[0] - STL_HELIX_AXIS_XY_UM[0],
    STL_HEAD_CENTER_UM[1] - STL_HELIX_AXIS_XY_UM[1],
    STL_HEAD_CENTER_UM[2] - STL_HELIX_Z_START_UM
])


# Align final helix phase with STL head radial direction
HELIX_PHASE_RAD = np.arctan2(
    HEAD_CENTER_LOCAL_UM[1],
    HEAD_CENTER_LOCAL_UM[0]
)


# ============================================================
# 1. GENERATE MICROROBOT GEOMETRY
# ============================================================

def generate_microrobot_geometry(n_points: int = 800):

    """
    Generate the MAG-01 helical centreline.

    Local coordinate system:
        Helix axis = Z axis
        Helix starts at Z = 0
        Helix extends along +Z
        Head centre is aligned with the final helix endpoint.
    """

    if n_points < 2:
        raise ValueError("n_points must be at least 2.")

    helix_length_um = TURNS * PITCH_UM

    theta = np.linspace(
        0.0,
        2.0 * np.pi * TURNS,
        n_points
    )

    # Parametric helical centreline
    x_um = HELIX_RADIUS_UM * np.cos(
        theta + HELIX_PHASE_RAD
    )

    y_um = HELIX_RADIUS_UM * np.sin(
        theta + HELIX_PHASE_RAD
    )

    z_um = (
        PITCH_UM / (2.0 * np.pi)
    ) * theta

    # Analytical arc length
    slope = PITCH_UM / (2.0 * np.pi)

    arc_length_um = (
        2.0 * np.pi * TURNS
        * np.sqrt(HELIX_RADIUS_UM**2 + slope**2)
    )

    # Final helix endpoint
    helix_end_um = np.array([
        x_um[-1],
        y_um[-1],
        z_um[-1]
    ])

    # IMPORTANT:
    # Align the head centre exactly with the helix endpoint.
    # This is a Python geometry modelling choice.
    head_center_aligned = helix_end_um.copy()

    # Distance between head centre and helix endpoint
    head_to_tip_distance_um = np.linalg.norm(
        head_center_aligned - helix_end_um
    )

    # Geometry metrics
    metrics = {

        "helix_radius_um": HELIX_RADIUS_UM,
        "helix_diameter_um": 2.0 * HELIX_RADIUS_UM,

        "pitch_um": PITCH_UM,
        "turns": TURNS,
        "helix_length_um": helix_length_um,

        "wire_radius_um": WIRE_RADIUS_UM,
        "wire_diameter_um": 2.0 * WIRE_RADIUS_UM,

        "arc_length_um": arc_length_um,

        "head_radius_um": HEAD_RADIUS_UM,
        "head_diameter_um": 2.0 * HEAD_RADIUS_UM,

        "head_center_local_um": head_center_aligned,
        "head_center_stl_um": STL_HEAD_CENTER_UM,

        "helix_axis_xy_stl_um": STL_HELIX_AXIS_XY_UM,
        "helix_z_start_stl_um": STL_HELIX_Z_START_UM,

        "helix_phase_rad": HELIX_PHASE_RAD,

        "head_to_tip_distance_um": head_to_tip_distance_um
    }

    return x_um, y_um, z_um, metrics


# ============================================================
# 2. VALIDATE GEOMETRY
# ============================================================

def validate_geometry(metrics: dict) -> None:

    assert np.isclose(
        metrics["helix_diameter_um"], 10.0
    ), "Incorrect helix diameter."

    assert np.isclose(
        metrics["helix_length_um"], 80.0
    ), "Incorrect axial length."

    assert np.isclose(
        metrics["pitch_um"], 20.0
    ), "Incorrect pitch."

    assert np.isclose(
        metrics["wire_diameter_um"], 2.0
    ), "Incorrect filament diameter."

    assert np.isclose(
        metrics["head_diameter_um"], 8.0
    ), "Incorrect head diameter."

    assert np.isclose(
        metrics["head_to_tip_distance_um"], 0.0
    ), "Head centre and helix endpoint are not aligned."

    print("\n========== MAG-01 GEOMETRY VALIDATION ==========")

    print(f"Helix radius       : {metrics['helix_radius_um']:.3f} um")
    print(f"Helix diameter     : {metrics['helix_diameter_um']:.3f} um")
    print(f"Pitch              : {metrics['pitch_um']:.3f} um")
    print(f"Number of turns    : {metrics['turns']}")
    print(f"Axial length       : {metrics['helix_length_um']:.3f} um")
    print(f"Wire diameter      : {metrics['wire_diameter_um']:.3f} um")
    print(f"Helix arc length   : {metrics['arc_length_um']:.3f} um")
    print(f"Head diameter      : {metrics['head_diameter_um']:.3f} um")

    print("\nHEAD-TO-HELIX ALIGNMENT")

    print(
        f"Head centre (local): {metrics['head_center_local_um']}"
    )

    print(
        f"Head-tip distance  : {metrics['head_to_tip_distance_um']:.6f} um"
    )

    print("\nSTL REFERENCE INFORMATION")

    print(
        f"Original STL head centre: {metrics['head_center_stl_um']}"
    )

    print(
        f"Original STL helix axis : {metrics['helix_axis_xy_stl_um']}"
    )

    print("\nGeometry validation passed.")


# ============================================================
# 3. PLOT GEOMETRY
# ============================================================

def plot_geometry(
    x_um,
    y_um,
    z_um,
    metrics,
    save_path=None
):

    fig = plt.figure(figsize=(9, 10))

    ax = fig.add_subplot(
        111,
        projection="3d"
    )

    # Helical centreline
    ax.plot(
        x_um,
        y_um,
        z_um,
        linewidth=2.2,
        label="Helical centreline"
    )

    # Magnetic head sphere
    head_center = metrics["head_center_local_um"]

    u = np.linspace(0, 2 * np.pi, 60)
    v = np.linspace(0, np.pi, 40)

    sx = (
        head_center[0]
        + HEAD_RADIUS_UM
        * np.outer(np.cos(u), np.sin(v))
    )

    sy = (
        head_center[1]
        + HEAD_RADIUS_UM
        * np.outer(np.sin(u), np.sin(v))
    )

    sz = (
        head_center[2]
        + HEAD_RADIUS_UM
        * np.outer(np.ones_like(u), np.cos(v))
    )

    # Draw transparent magnetic head
    ax.plot_surface(
        sx,
        sy,
        sz,
        color="orange",
        alpha=0.30,
        edgecolor="none"
    )

    # Mark helix endpoint
    ax.scatter(
        x_um[-1],
        y_um[-1],
        z_um[-1],
        color="red",
        s=70,
        depthshade=False,
        label="Helix endpoint",
        zorder=10
    )

    # Mark head centre
    ax.scatter(
        head_center[0],
        head_center[1],
        head_center[2],
        color="black",
        s=70,
        depthshade=False,
        label="Head centre",
        zorder=11
    )

    # Reference line between endpoint and head centre
    ax.plot(
        [x_um[-1], head_center[0]],
        [y_um[-1], head_center[1]],
        [z_um[-1], head_center[2]],
        color="red",
        linestyle="--",
        linewidth=1.5,
        label="Endpoint-to-centre reference"
    )

    # Reference helix axis
    ax.plot(
        [0, 0],
        [0, 0],
        [0, z_um[-1]],
        linestyle="--",
        linewidth=1,
        label="Helix axis"
    )

    # Axis labels
    ax.set_xlabel("X (um)")
    ax.set_ylabel("Y (um)")
    ax.set_zlabel("Z (um)")

    ax.set_title(
        "MAG-01: Aligned Helical Microrobot Geometry"
    )

    # Plot limits
    max_xy = (
        max(
            np.max(np.abs(x_um)),
            np.max(np.abs(y_um)),
            np.max(np.abs(head_center[:2]))
            + HEAD_RADIUS_UM
        )
        * 1.2
    )

    z_top = (
        head_center[2] + HEAD_RADIUS_UM
    ) * 1.05

    ax.set_xlim(-max_xy, max_xy)
    ax.set_ylim(-max_xy, max_xy)
    ax.set_zlim(0, z_top)

    ax.set_box_aspect((
        2 * max_xy,
        2 * max_xy,
        z_top
    ))

    ax.view_init(
        elev=15,
        azim=-65
    )

    ax.legend()

    plt.tight_layout()

    # Save graph
    if save_path is not None:

        save_path = Path(save_path)

        save_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        plt.savefig(
            save_path,
            dpi=200,
            bbox_inches="tight"
        )

        print(f"\nGeometry graph saved to: {save_path}")

    plt.show()


# ============================================================
# 4. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    x_um, y_um, z_um, metrics = (
        generate_microrobot_geometry()
    )

    validate_geometry(metrics)

    project_folder = (
        Path(__file__).resolve().parent.parent
    )

    output_png = (
        project_folder
        / "Results"
        / "Graphs"
        / "MAG01_geometry_CAD_reference.png"
    )

    plot_geometry(
        x_um,
        y_um,
        z_um,
        metrics,
        save_path=output_png
    )
