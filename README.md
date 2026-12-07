# MAG-01: 3D Helical Magnetic Microrobot Design and Computational Locomotion Modelling

**Project type:** Independent computational engineering project  
**Domain:** Mechatronics | Microrobotics | Hydrodynamics | Magnetic Actuation  
**CAD software:** Autodesk Fusion 360  
**Programming language:** Python 3  
**Model:** Resistive Force Theory (RFT) with simplified magnetic rotational dynamics  
**Project status:** CAD design and computational modelling completed; experimental validation not performed.

---

## 1. Project Overview

MAG-01 is an independent engineering project focused on the CAD design and computational investigation of a three-dimensional helical magnetic microrobot.

The project explores how a rotating helical structure can generate translational motion in a viscous fluid through rotation–translation coupling. A simplified magnetic actuation model is also developed to investigate synchronous rotation, phase lag and step-out behaviour under an externally applied rotating magnetic field.

The work combines parametric CAD geometry, low-Reynolds-number hydrodynamic modelling, numerical simulation and parameter studies using Python.

The project is intended as a computational engineering study of helical microswimmer principles. It is not a fabricated or experimentally tested microrobot.

## 2. Research Motivation

Helical microswimmers are an important class of magnetically actuated microrobotic systems. Their propulsion mechanism is inspired by the helical motion of microorganisms such as bacteria.

At sufficiently low Reynolds numbers, reciprocal motion does not produce net propulsion in the same way as it does at macroscopic scales. A rotating helical structure, however, can couple rotational motion to translation through the surrounding fluid.

Magnetic actuation offers a potential method of remotely controlling the orientation and rotation of small robotic structures.

Understanding the relationship between geometry, hydrodynamic resistance, rotational frequency, magnetic torque and fluid viscosity is therefore important when studying helical microswimmer behaviour.

MAG-01 investigates these relationships through a simplified computational model.

## 3. Project Objectives

The main objectives are:

1. Develop a three-dimensional helical microrobot geometry in Autodesk Fusion 360.
2. Establish a parametric representation of the helical structure using Python.
3. Calculate approximate hydrodynamic resistance coefficients using Resistive Force Theory.
4. Investigate rotation–translation coupling and predicted swimming speed.
5. Develop a simplified magnetic torque and rotational phase-lag model.
6. Estimate the synchronous-to-asynchronous transition and step-out frequency.
7. Study the influence of fluid viscosity and magnetic-field strength.
8. Perform numerical consistency checks and document model limitations.

## 4. CAD Design and Geometry

The microrobot consists of a helical filament and a spherical terminal head.

The terminal head is represented as a proposed magnetic component in the computational design. Its actual magnetic material properties have not been measured or experimentally characterised.

### 4.1 Nominal design parameters

| Parameter | Symbol | Nominal value |
|---|---|---:|
| Helix radius | R | 5 µm |
| Helix diameter | 2R | 10 µm |
| Helical pitch | P | 20 µm |
| Filament radius | a | 1 µm |
| Filament diameter | 2a | 2 µm |
| Number of turns | N | 4 |
| Axial helix length | NP | 80 µm |
| Head radius | r_h | 4 µm |
| Head diameter | 2r_h | 8 µm |

These are nominal design parameters. Individual feature dimensions should be distinguished from overall CAD bounding-box measurements.

### 4.2 Parametric helix representation

The helical centreline is represented by:

\[
x(\theta)=R\cos\theta
\]

\[
y(\theta)=R\sin\theta
\]

\[
z(\theta)=\frac{P\theta}{2\pi}
\]

where:

\[
0\leq\theta\leq2\pi N
\]

The nominal axial length is:

\[
L=NP=4(20)=80\ \mu m
\]

### 4.3 CAD deliverables

The CAD directory contains the available design and exchange files:

- Native Fusion 360 design (`.f3d`).
- STEP solid-model export (`.step`).
- STL mesh export (`.stl`).
- CAD screenshots showing different views.
- CAD export and design notes.

The STEP and STL exports were inspected for solid and mesh connectivity. These checks establish geometric connectivity in the exported models, not physical joint strength or material bonding.

## 5. Mathematical and Physical Model

### 5.1 Low-Reynolds-number hydrodynamics

The model assumes a viscous Newtonian fluid and investigates motion in a low-Reynolds-number regime.

The Reynolds number is:

\[
Re=\frac{\rho UL}{\mu}
\]

where:

- \(\rho\) is fluid density,
- \(U\) is characteristic translational velocity,
- \(L\) is characteristic length,
- \(\mu\) is dynamic viscosity.

The nominal reference fluid properties are:

| Parameter | Value |
|---|---:|
| Dynamic viscosity | 1.0 × 10⁻³ Pa·s |
| Density | 1000 kg/m³ |

These are reference modelling inputs, not measured properties of a specific biological environment.

### 5.2 Resistive Force Theory

Resistive Force Theory (RFT) approximates the hydrodynamic force acting on a slender filament by resolving local motion into components parallel and perpendicular to the filament tangent.

The local force per unit length is represented by:

\[
\mathbf f=
-\xi_{\parallel}\mathbf v_{\parallel}
-\xi_{\perp}\mathbf v_{\perp}
\]

where:

- \(\xi_{\parallel}\) is the parallel drag coefficient,
- \(\xi_{\perp}\) is the perpendicular drag coefficient,
- \(\mathbf v_{\parallel}\) and \(\mathbf v_{\perp}\) are local velocity components.

The local contributions are integrated along the helical filament to obtain approximate hydrodynamic resistance coefficients.

### 5.3 Rotation–translation coupling

The hydrodynamic resistance relationship is written as:

\[
\begin{bmatrix}
F\\
T
\end{bmatrix}
=
\begin{bmatrix}
A&-C\\
-C&D
\end{bmatrix}
\begin{bmatrix}
U\\
\Omega
\end{bmatrix}
\]

where:

- \(F\) is axial force,
- \(T\) is axial torque,
- \(A\) is translational resistance,
- \(C\) is rotation–translation coupling,
- \(D\) is rotational resistance,
- \(U\) is axial translational velocity,
- \(\Omega\) is angular velocity.

For force-free swimming:

\[
F=0
\]

Therefore:

\[
U=\frac{C}{A}\Omega
\]

This relationship is used to calculate the predicted translational velocity from the rotation rate.

The effective rotational resistance under the force-free condition is:

\[
D_{\mathrm{eff}}=D-\frac{C^2}{A}
\]

### 5.4 Spherical-head contribution

The model includes approximate translational and rotational Stokes drag contributions from a spherical head:

\[
A_{\mathrm{head}}=6\pi\mu r_h
\]

\[
D_{\mathrm{head}}=8\pi\mu r_h^3
\]

The head is treated as centred on the rotation axis in this approximation. Off-axis orbital rotational drag and head–filament hydrodynamic interactions are not included.

### 5.5 Magnetic actuation model

The simplified magnetic actuation model considers the torque on an assumed magnetic moment in an external magnetic field:

\[
T_m=mB\sin\phi
\]

where:

- \(m\) is magnetic moment,
- \(B\) is magnetic-field magnitude,
- \(\phi\) is the phase difference between the magnetic moment and applied field.

The approximate step-out condition is:

\[
mB=D_{\mathrm{eff}}\Omega_{\mathrm{so}}
\]

Thus:

\[
f_{\mathrm{so}}=
\frac{mB}{2\pi D_{\mathrm{eff}}}
\]

The magnetic moment used in the illustrative simulations is an assumed model input. It is not a measured property of the CAD head.

The dynamic phase-lag model investigates the response below and above the predicted synchronous-rotation threshold.

## 6. Python Implementation

The computational work is divided into separate modules.

| File | Function |
|---|---|
| `geometry.py` | Generates and validates the parametric helical geometry |
| `hydrodynamics.py` | Calculates local drag coefficients and hydrodynamic resistance |
| `locomotion.py` | Calculates predicted translation from rotational motion |
| `magnetic_actuation.py` | Investigates magnetic actuation relationships |
| `magnetic_sensitivity.py` | Studies the effect of assumed magnetic moment and field strength |
| `magnetic_dynamics.py` | Simulates rotational phase lag and step-out behaviour |
| `magnetic_parameter_study.py` | Studies viscosity and magnetic-field parameter variations |
| `model_validation.py` | Performs numerical consistency and low-Reynolds-number checks |

The scripts use Python 3 with NumPy, SciPy, Matplotlib and Pandas.

## 7. Computational Results

### 7.1 Hydrodynamic resistance

For the nominal geometry, reference fluid viscosity and an 800-point numerical discretisation, the head-inclusive model produced:

| Coefficient | Calculated value |
|---|---:|
| A | 7.716835 × 10⁻⁷ N·s/m |
| C | 6.504292 × 10⁻¹³ N·s |
| D | 1.597391 × 10⁻¹⁷ N·m·s |
| D_eff | 1.542569 × 10⁻¹⁷ N·m·s |

The calculated resistance matrix was positive definite for the tested nominal case.

### 7.2 Numerical convergence

The hydrodynamic resistance calculation was repeated using different discretisation sizes.

| Number of points | A (N·s/m) | C (N·s) | D (N·m·s) |
|---:|---:|---:|---:|
| 200 | 7.713012 × 10⁻⁷ | 6.490963 × 10⁻¹³ | 1.591573 × 10⁻¹⁷ |
| 400 | 7.716074 × 10⁻⁷ | 6.501638 × 10⁻¹³ | 1.596232 × 10⁻¹⁷ |
| 800 | 7.716835 × 10⁻⁷ | 6.504292 × 10⁻¹³ | 1.597391 × 10⁻¹⁷ |
| 1600 | 7.717024 × 10⁻⁷ | 6.504954 × 10⁻¹³ | 1.597681 × 10⁻¹⁷ |
| 3200 | 7.717072 × 10⁻⁷ | 6.505119 × 10⁻¹³ | 1.597753 × 10⁻¹⁷ |

The resistance coefficients approach stable values as the number of discretisation points increases. This is a numerical convergence check, not experimental validation or proof of RFT accuracy.

### 7.3 Magnetic step-out simulation

For the illustrative assumptions:

- Magnetic moment: \(m=10^{-14}\ \mathrm{A\,m^2}\)
- Magnetic field: \(B=10\ \mathrm{mT}\)
- Effective rotational resistance: \(D_{\mathrm{eff}}=1.542569\times10^{-17}\ \mathrm{N\,m\,s}\)

The analytical step-out estimate is approximately:

\[
f_{\mathrm{so}}=1.031753\ \mathrm{Hz}
\]

The simplified phase-lag simulation showed synchronous rotation below the predicted threshold and asynchronous behaviour above it.

Selected simulated results:

| Frequency ratio | Field frequency (Hz) | Mean body frequency (Hz) | Mean speed (µm/s) |
|---:|---:|---:|---:|
| 0.25 | 0.25794 | 0.25794 | 1.36602 |
| 0.75 | 0.77381 | 0.77381 | 4.09805 |
| 0.95 | 0.98017 | 0.98017 | 5.19087 |
| 1.00 | 1.03175 | 1.03164 | 5.46347 |
| 1.05 | 1.08334 | 0.72872 | 3.85921 |
| 1.25 | 1.28969 | 0.51576 | 2.73142 |
| 2.00 | 2.06351 | 0.27666 | 1.46514 |

These values are predictions from the simplified computational model under assumed magnetic properties. They are not measured swimming speeds.

### 7.4 Parameter study

The parameter study examined changes in fluid viscosity and magnetic-field strength while holding the illustrative magnetic moment fixed.

The model predicts:

- Increasing viscosity increases hydrodynamic resistance and reduces the step-out frequency.
- Increasing magnetic-field strength increases available magnetic torque and raises the step-out frequency.
- At a fixed synchronous rotation frequency, the idealised linear RFT model predicts viscosity-independent speed for unchanged geometry and fluid assumptions.

These trends apply to the assumptions of the present model and should not be interpreted as validated performance in blood or confined biological environments.

## 8. Numerical Checks and Validation

The following computational checks were performed:

1. **Geometry checks:** Nominal dimensions and generated parametric geometry were checked in Python.
2. **Resistance-matrix check:** Positive definiteness was evaluated for tested cases.
3. **Numerical convergence:** Resistance coefficients were compared at 200, 400, 800, 1600 and 3200 discretisation points.
4. **Viscosity scaling:** Resistance coefficients were checked for linear scaling with dynamic viscosity.
5. **Reynolds-number estimates:** Translational and rotational Reynolds numbers were calculated using specified characteristic lengths.
6. **Magnetic response:** Synchronous and asynchronous rotational behaviour was investigated in the simplified phase-lag model.

The maximum translational Reynolds number reported in the tested cases was approximately \(2.62\times10^{-3}\). The rotational Reynolds-number estimate depends on the characteristic length used; using the 80 µm overall length gave a maximum of approximately 0.249, while using the 5 µm helix radius gave approximately \(9.72\times10^{-4}\).

These checks assess numerical consistency and the plausibility of low-Reynolds-number assumptions. They do not independently validate the physical accuracy of the model.

## 9. Assumptions and Limitations

The current model has the following limitations:

- Resistive Force Theory is an approximate slender-filament hydrodynamic method.
- The fluid is treated as an unbounded Newtonian fluid.
- Vessel walls, confinement and nearby boundaries are not modelled.
- Head–filament hydrodynamic interactions are omitted.
- The spherical head is modelled using simplified Stokes drag contributions.
- The magnetic moment is assumed rather than experimentally measured.
- The magnetic head material and composition have not been experimentally characterised.
- The magnetic phase-lag model is simplified and overdamped.
- Brownian fluctuations and other microscale disturbances are not included.
- No physical prototype has been fabricated or experimentally tested.
- No blood-flow, biological compatibility, clot interaction or clot-disruption experiments have been conducted.

Consequently, MAG-01 should be interpreted as an independent computational design and modelling study, not a validated biomedical microrobot.

## 10. Installation and Execution

### Requirements

- Python 3
- NumPy
- SciPy
- Matplotlib
- Pandas

### Install dependencies

From the project root directory:

```bash
python -m pip install -r requirements.txt
```

### Run the scripts

Run from the project root directory:

```bash
python Python/geometry.py
python Python/hydrodynamics.py
python Python/locomotion.py
python Python/magnetic_actuation.py
python Python/magnetic_sensitivity.py
python Python/magnetic_dynamics.py
python Python/magnetic_parameter_study.py
python Python/model_validation.py
```

The scripts generate numerical outputs, CSV files and plots in the project results directories, according to their implementation.

For reproducibility, use the same input parameters and software dependencies recorded with the project.

## 11. Repository Structure

```text
MAG-01-Magnetic-Microrobot/
│
├── CAD/
│   ├── Fusion_Files/
│   ├── STL_Exports/
│   └── Screenshots/
│
├── Python/
│   ├── geometry.py
│   ├── hydrodynamics.py
│   ├── locomotion.py
│   ├── magnetic_actuation.py
│   ├── magnetic_sensitivity.py
│   ├── magnetic_dynamics.py
│   ├── magnetic_parameter_study.py
│   └── model_validation.py
│
├── Results/
│   ├── Data/
│   └── Graphs/
│
├── Research/
│   ├── assumptions.md
│   ├── equations.md
│   └── daily_log.md
│
├── README.md
├── requirements.txt
└── .gitignore
```

## 12. References

The theoretical background and modelling approach are informed by published work on flagellar hydrodynamics, helical propulsion, low-Reynolds-number swimming and magnetic microswimmers.

1. J. Gray and G. J. Hancock, “The propulsion of sea-urchin spermatozoa,” *Journal of Experimental Biology*, vol. 32, pp. 802–814, 1955.
2. J. L. Lighthill, “Flagellar hydrodynamics,” *SIAM Review*, vol. 18, no. 2, pp. 161–230, 1976.
3. E. Lauga and T. R. Powers, “The hydrodynamics of swimming microorganisms,” *Reports on Progress in Physics*, vol. 72, 096601, 2009. DOI: 10.1088/0034-4885/72/9/096601.
4. H. C. Fu, M. Jabbarzadeh, and F. Meshkati, “Magnetization directions and geometries of helical microswimmers for linear velocity-frequency response,” *Physical Review E*, vol. 91, 043011, 2015. DOI: 10.1103/PhysRevE.91.043011.
5. P. H. Htet and E. Lauga, “Load-dependent resistive-force theory for helical filaments,” *Philosophical Transactions of the Royal Society A*, vol. 383, 20240260, 2025. DOI: 10.1098/rsta.2024.0260.
6. A. Fazeli, V. Thakore, T. Ala-Nissila, and M. Karttunen, “Non-Stokesian dynamics of magnetic helical nanoswimmers under confinement,” *PNAS Nexus*, vol. 3, no. 5, pgae182, 2024. DOI: 10.1093/pnasnexus/pgae182.
7. H. Zhou, C. C. Mayorga-Martinez, S. Pané, L. Zhang, and M. Pumera, “Magnetically Driven Micro and Nanorobots,” *Chemical Reviews*, vol. 121, no. 8, pp. 4999–5041, 2021. DOI: 10.1021/acs.chemrev.0c01234.

These references provide theoretical and research context. They are not sources of experimental results claimed for MAG-01.

## 13. Author Contribution and Project Status

MAG-01 was developed as an independent student engineering project.

The work includes:

- Three-dimensional CAD design in Autodesk Fusion 360.
- Parametric geometry implementation in Python.
- Approximate hydrodynamic resistance modelling.
- Rotation–translation coupling calculations.
- Simplified magnetic actuation and phase-lag simulations.
- Numerical convergence and consistency checks.
- Generation and organisation of computational results.
- Technical documentation of assumptions and limitations.

**Current status:** Computational design and modelling study. Physical fabrication, experimental characterisation and experimental validation remain future work.

---

*MAG-01 — Independent engineering study of helical magnetic microrobot design and computational locomotion modelling.*
