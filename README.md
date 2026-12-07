
# MAG-01 — 3D Helical Magnetic Microrobot Design and Viscous Locomotion Simulation

**An independent CAD and computational modelling project**

---

## 1. Project Overview

MAG-01 is an independent engineering project focused on the geometric design and computational modelling of a helical microrobot intended to investigate magnetically driven locomotion in a low-Reynolds-number viscous environment.

The project combines:

- Three-dimensional CAD modelling using Autodesk Fusion 360.
- Parametric helical geometry.
- Hydrodynamic modelling using Resistive Force Theory (RFT).
- Rotation–translation coupling analysis.
- Simplified magnetic actuation and step-out analysis.
- Numerical convergence and model-consistency checks.
- Parameter studies involving fluid viscosity and magnetic field strength.

The computational model investigates how rotation of a helical structure can generate translation through hydrodynamic coupling.

**Project status:** Independent computational modelling study. No physical prototype or experimental validation has been completed.

---

## 2. Research Motivation

Helical microorganisms such as bacteria use rotating flagella to generate motion in viscous environments.

At sufficiently small scales, viscous forces become dominant over inertial forces. This makes conventional intuition about swimming and propulsion at larger scales less applicable.

Artificial helical microswimmers are therefore an interesting subject in microrobotics research.

MAG-01 explores the underlying engineering principles of this type of locomotion through CAD design, mathematical modelling and numerical simulation.

The project is motivated by research into magnetically actuated mobile microrobots, including potential biomedical applications. It does not demonstrate operation inside blood vessels or biological clot disruption.

---

## 3. Project Objectives

1. Develop a three-dimensional helical microrobot geometry.
2. Define nominal geometric parameters for the helix and terminal head.
3. Implement a parametric geometry model in Python.
4. Estimate hydrodynamic resistance coefficients using Resistive Force Theory.
5. Investigate rotation–translation coupling.
6. Estimate synchronous magnetic rotation limits using a simplified torque balance.
7. Simulate phase lag and asynchronous rotation beyond step-out.
8. Study the effects of viscosity and magnetic field strength.
9. Perform numerical convergence and consistency checks.
10. Document the assumptions and limitations of the computational model.

---

## 4. CAD Design

### 4.1 CAD software

- Autodesk Fusion 360
- Three-dimensional solid modelling
- STL geometry export

The CAD model consists of a helical filament and a spherical terminal head intended to represent a proposed magnetic actuation component.

The head's magnetic material properties have not been experimentally characterised. Its magnetic role is a modelling assumption rather than a demonstrated material property.

### 4.2 Nominal geometric parameters

| Parameter | Symbol | Nominal value |
|---|---|---:|
| Helix radius | R | 5 µm |
| Helix diameter | 2R | 10 µm |
| Helical pitch | P | 20 µm |
| Number of turns | N | 4 |
| Axial helix length | NP | 80 µm |
| Filament radius | a | 1 µm |
| Filament diameter | 2a | 2 µm |
| Head radius | r_h | 4 µm |
| Head diameter | 2r_h | 8 µm |

These are the nominal dimensions used in the computational geometry model. They should not be interpreted as independently verified measurements of every CAD feature.

### 4.3 CAD images

Add the actual Fusion 360 screenshots to the repository and use these paths:

- `CAD/Screenshots/MAG01_Isometric_View.png`
- `CAD/Screenshots/MAG01_Front_View.png`
- `CAD/Screenshots/MAG01_Side_View.png`
- `CAD/Screenshots/MAG01_Top_View.png`

Example:

![MAG-01 CAD isometric view](CAD/Screenshots/MAG01_Isometric_View.png)

*Figure 1. Isometric view of the MAG-01 helical microrobot CAD model.*

![MAG-01 CAD front view](CAD/Screenshots/MAG01_Front_View.png)

*Figure 2. Front view of the CAD geometry.*

![MAG-01 CAD side view](CAD/Screenshots/MAG01_Side_View.png)

*Figure 3. Side view of the CAD geometry.*

![MAG-01 CAD top view](CAD/Screenshots/MAG01_Top_View.png)

*Figure 4. Top view of the CAD geometry.*

**Note:** These figures should be the actual project screenshots, not illustrative or generated images.

---

## 5. Mathematical Model

### 5.1 Parametric helical geometry

The helical centreline is defined by:

```text
x(θ) = R cos(θ)

y(θ) = R sin(θ)

z(θ) = P θ / (2π)
```

where:

- R = helix radius
- P = axial pitch
- θ = angular parameter

For four complete turns:

```text
0 ≤ θ ≤ 8π
```

The nominal axial length is:

```text
L = N × P

L = 4 × 20 µm

L = 80 µm
```

The Python geometry implementation generates the helical centreline from these parameters.

### 5.2 Low-Reynolds-number flow

The Reynolds number is used to compare inertial and viscous effects.

```text
Re = ρ U L / μ
```

where:

- ρ = fluid density
- U = characteristic translational velocity
- L = characteristic length
- μ = dynamic viscosity

For rotational motion, a corresponding rotational Reynolds number is estimated as:

```text
Re_rot = ρ Ω L² / μ
```

where Ω is angular velocity in radians per second.

The model uses water-like reference fluid properties:

| Property | Value |
|---|---:|
| Dynamic viscosity | 1.0 × 10⁻³ Pa·s |
| Density | 1000 kg/m³ |

These are reference modelling inputs, not measured properties of a particular biological environment.

### 5.3 Resistive Force Theory

Resistive Force Theory (RFT) approximates the hydrodynamic force acting on a slender filament by resolving local velocity into components parallel and perpendicular to the filament tangent.

The local force per unit length is represented by:

```text
f = -ξ_parallel v_parallel t
    -ξ_perpendicular v_perpendicular n
```

where:

- ξ_parallel = parallel drag coefficient
- ξ_perpendicular = perpendicular drag coefficient
- v_parallel = local velocity parallel to the filament
- v_perpendicular = local velocity perpendicular to the filament
- t and n = local tangent and perpendicular directions

The local contributions are integrated along the helical filament to estimate hydrodynamic resistance coefficients.

RFT is an approximate model. It does not fully resolve three-dimensional fluid flow or hydrodynamic interactions between separate parts of the robot.

### 5.4 Rotation–translation coupling

The hydrodynamic resistance relationship is written as:

```text
[F]   [ A  -C ] [ U     ]
[T] = [ -C  D ] [ Ω     ]
```

where:

- F = axial force
- T = axial torque
- U = translational velocity
- Ω = angular velocity
- A = translational resistance coefficient
- C = rotation–translation coupling coefficient
- D = rotational resistance coefficient

For force-free swimming:

```text
F = 0
```

Therefore:

```text
0 = A U - C Ω
```

and:

```text
U = (C / A) Ω
```

Since:

```text
Ω = 2πf
```

the predicted swimming speed is:

```text
U = (C / A) × 2πf
```

where f is the rotation frequency in revolutions per second (Hz).

The sign of C determines the direction of translation under the selected coordinate and rotation convention.

### 5.5 Effective rotational resistance

The effective rotational resistance under the force-free condition is:

```text
D_eff = D - C² / A
```

This coefficient is used in the simplified magnetic torque balance.

### 5.6 Magnetic torque and step-out frequency

The magnetic torque magnitude for a magnetic moment in a uniform magnetic field is:

```text
T_m = m B sin(φ)
```

where:

- m = magnetic moment magnitude
- B = magnetic flux density
- φ = angular phase difference between the magnetic moment and the field

The maximum available magnetic torque is:

```text
T_m,max = m B
```

For the simplified synchronous rotation model:

```text
T_drag = D_eff Ω
```

At the step-out threshold:

```text
m B = D_eff Ω_so
```

Thus:

```text
Ω_so = m B / D_eff
```

and:

```text
f_so = m B / (2π D_eff)
```

The magnetic moment is an assumed model input, not a measured property of the CAD head.

---

## 6. Python Implementation

The computational implementation is organised into separate modules.

| File | Purpose |
|---|---|
| `geometry.py` | Generates and checks parametric helical geometry |
| `hydrodynamics.py` | Estimates hydrodynamic resistance coefficients using RFT |
| `locomotion.py` | Calculates force-free swimming speed from rotation–translation coupling |
| `magnetic_sensitivity.py` | Estimates analytical magnetic step-out behaviour and magnetic-moment sensitivity |
| `magnetic_dynamics.py` | Simulates simplified magnetic phase lag and asynchronous rotation |
| `magnetic_parameter_study.py` | Studies the effects of viscosity and magnetic field strength |
| `model_validation.py` | Performs numerical and consistency checks |

### 6.1 Main computational workflow

1. Generate the parametric helical geometry.
2. Calculate local drag coefficients.
3. Integrate local hydrodynamic contributions along the filament.
4. Estimate the resistance coefficients A, C and D.
5. Calculate effective rotational resistance.
6. Calculate force-free translational velocity.
7. Estimate analytical magnetic step-out frequency.
8. Simulate phase response below and above step-out.
9. Investigate selected viscosity and magnetic field conditions.
10. Perform numerical convergence and consistency checks.

---

## 7. Numerical Results

### 7.1 Hydrodynamic coefficients

For the nominal geometry, the 800-point hydrodynamic calculation produced:

| Quantity | Calculated value |
|---|---:|
| Parallel drag coefficient | 3.302357 × 10⁻³ N·s/m² |
| Perpendicular drag coefficient | 5.230242 × 10⁻³ N·s/m² |
| A_filament | 6.962852 × 10⁻⁷ N·s/m |
| C_filament | 6.504292 × 10⁻¹³ N·s |
| D_filament | 1.436542 × 10⁻¹⁷ N·m·s |
| A_head | 7.539822 × 10⁻⁸ N·s/m |
| D_head | 1.608495 × 10⁻¹⁸ N·m·s |
| A_total | 7.716835 × 10⁻⁷ N·s/m |
| C_total | 6.504292 × 10⁻¹³ N·s |
| D_total | 1.597391 × 10⁻¹⁷ N·m·s |
| D_eff | 1.542569 × 10⁻¹⁷ N·m·s |

The head contribution is included through approximate translational and rotational Stokes drag terms.

The spherical head is assumed to be centred on the rotation axis. Its contribution to the rotation–translation coupling coefficient is neglected.

### 7.2 Numerical convergence

The hydrodynamic calculation was evaluated using different discretisation point counts.

| Points | A (N·s/m) | C (N·s) | D (N·m·s) |
|---:|---:|---:|---:|
| 200 | 7.713012 × 10⁻⁷ | 6.490963 × 10⁻¹³ | 1.591573 × 10⁻¹⁷ |
| 400 | 7.716074 × 10⁻⁷ | 6.501638 × 10⁻¹³ | 1.596232 × 10⁻¹⁷ |
| 800 | 7.716835 × 10⁻⁷ | 6.504292 × 10⁻¹³ | 1.597391 × 10⁻¹⁷ |
| 1600 | 7.717024 × 10⁻⁷ | 6.504954 × 10⁻¹³ | 1.597681 × 10⁻¹⁷ |
| 3200 | 7.717072 × 10⁻⁷ | 6.505119 × 10⁻¹³ | 1.597753 × 10⁻¹⁷ |

The coefficients approach stable values as the number of discretisation points increases.

The approximate changes between 800 and 3200 points were:

- A: 0.0031%
- C: 0.0127%
- D: 0.0227%

This is a numerical discretisation convergence check. It does not establish the physical accuracy of RFT.

### 7.3 Analytical magnetic step-out estimate

For the illustrative parameter set:

```text
Magnetic moment, m = 1 × 10⁻¹⁴ A·m²

Magnetic field, B = 10 mT

Effective rotational resistance,
D_eff = 1.542569 × 10⁻¹⁷ N·m·s
```

The analytical step-out estimate is:

```text
f_so = 1.031753 Hz
```

This is a model prediction based on the assumed magnetic moment and field strength. It is not an experimentally measured operating limit.

### 7.4 Dynamic phase-lag simulation

The simplified phase-dynamics model produced the following illustrative frequency response:

| Frequency ratio | Field frequency (Hz) | Mean body frequency (Hz) | Mean speed (µm/s) | Regime |
|---:|---:|---:|---:|---|
| 0.25 | 0.25794 | 0.25794 | 1.36602 | Synchronous |
| 0.75 | 0.77381 | 0.77381 | 4.09805 | Synchronous |
| 0.95 | 0.98017 | 0.98017 | 5.19087 | Synchronous |
| 1.00 | 1.03175 | 1.03164 | 5.46347 | Threshold |
| 1.05 | 1.08334 | 0.72872 | 3.85921 | Asynchronous |
| 1.25 | 1.28969 | 0.51576 | 2.73142 | Asynchronous |
| 2.00 | 2.06351 | 0.27666 | 1.46514 | Asynchronous |

Below step-out, the simulated body rotation follows the applied field rotation.

Above step-out, the body no longer maintains continuous synchronous rotation. The model represents this through phase slips and reduced mean body rotation.

These are simulation results, not experimental measurements.

### 7.5 Viscosity and magnetic field parameter study

The parameter study used:

```text
Magnetic moment = 1 × 10⁻¹⁴ A·m²

Viscosity values:
0.5, 1.0, 2.0 and 5.0 mPa·s

Magnetic field values:
5, 10 and 20 mT
```

Predicted analytical step-out frequencies:

| Viscosity (mPa·s) | 5 mT (Hz) | 10 mT (Hz) | 20 mT (Hz) |
|---:|---:|---:|---:|
| 0.5 | 1.03175 | 2.06351 | 4.12701 |
| 1.0 | 0.51588 | 1.03175 | 2.06351 |
| 2.0 | 0.25794 | 0.51588 | 1.03175 |
| 5.0 | 0.10318 | 0.20635 | 0.41270 |

The model predicts:

- Increasing viscosity increases hydrodynamic resistance and reduces step-out frequency.
- Increasing magnetic field strength increases the available magnetic torque and increases step-out frequency.
- In the idealised linear synchronous model, the force-free speed at a fixed rotation frequency is independent of viscosity because the hydrodynamic resistance coefficients scale together.

These conclusions apply within the assumptions of the model.

---

## 8. Numerical Checks and Model Consistency

The following checks were implemented.

### 8.1 Discretisation convergence

The hydrodynamic coefficients were evaluated at 200, 400, 800, 1600 and 3200 points.

The results approached stable values as discretisation increased.

### 8.2 Resistance matrix checks

The resistance matrix was checked for positive definiteness.

The effective rotational resistance was also checked for positive values.

These checks support mathematical consistency of the calculated resistance model.

### 8.3 Viscosity scaling

The model was checked for linear scaling of hydrodynamic resistance with dynamic viscosity.

The maximum relative scaling error reported by the numerical check was approximately:

```text
4.44 × 10⁻¹⁶
```

This is consistent with floating-point numerical precision for the tested calculations.

### 8.4 Reynolds number estimates

The validation script calculated translational and rotational Reynolds number estimates.

At 75% of the analytical step-out frequency, the reported maximum values were:

| Check | Maximum value |
|---|---:|
| Translational Reynolds number | 2.622754 × 10⁻³ |
| Rotational Reynolds number using 80 µm | 2.489354 × 10⁻¹ |
| Rotational Reynolds number using 5 µm | 9.724041 × 10⁻⁴ |

The characteristic length affects the rotational Reynolds number substantially.

These estimates support examination of a viscous-flow approximation, but do not prove RFT accuracy or validate the physical microrobot.

---

## 9. Assumptions

The computational study uses the following assumptions:

1. The surrounding fluid is Newtonian.
2. The fluid is treated as unbounded.
3. The nominal fluid properties are constant.
4. The filament geometry is rigid.
5. The helical filament is modelled using Resistive Force Theory.
6. Head drag is approximated using spherical Stokes drag.
7. Hydrodynamic interactions between the head and filament are neglected.
8. Vessel-wall and confinement effects are not included.
9. The magnetic moment is an assumed model parameter.
10. The magnetic field is treated as uniform.
11. The magnetic phase-dynamics model is simplified and overdamped.
12. Brownian fluctuations are not included.

The assumed magnetic head architecture is a proposed design concept. Its composition, magnetic moment and mechanical properties have not been measured.

---

## 10. Limitations

MAG-01 is an independent computational study and has important limitations.

- No physical microrobot has been fabricated.
- No experimental locomotion tests have been performed.
- No magnetic moment has been measured.
- The magnetic head material has not been characterised.
- The head–filament mechanical connection has not been experimentally tested.
- The model does not include full computational fluid dynamics.
- RFT is an approximate hydrodynamic model.
- Vessel-wall effects and confinement are neglected.
- The model does not simulate blood as a complex biological fluid.
- No biological compatibility or clinical safety assessment has been performed.
- No blood clot disruption has been demonstrated.

Consequently, the calculated velocities and step-out frequencies should be interpreted as model predictions under specified assumptions, not as demonstrated device performance.

---

## 11. Installation and Execution

### 11.1 Requirements

- Python 3.12
- NumPy
- SciPy
- Matplotlib
- Pandas
- VS Code or another Python environment

### 11.2 Install dependencies

Open a terminal in the project directory and run:

```bash
python -m pip install numpy scipy matplotlib pandas
```

### 11.3 Run the scripts

Run the scripts from the project root directory.

```bash
python Python/geometry.py
```

```bash
python Python/hydrodynamics.py
```

```bash
python Python/locomotion.py
```

```bash
python Python/magnetic_sensitivity.py
```

```bash
python Python/magnetic_dynamics.py
```

```bash
python Python/magnetic_parameter_study.py
```

```bash
python Python/model_validation.py
```

The scripts generate numerical outputs, CSV files and plots according to their implementation.

Some scripts depend on modules in the same Python directory. If necessary, run them from that directory or configure the Python module search path accordingly.

---

## 12. Repository Structure

The intended repository organisation is:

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
│   ├── magnetic_sensitivity.py
│   ├── magnetic_dynamics.py
│   ├── magnetic_parameter_study.py
│   └── model_validation.py
│
├── Results/
│   ├── Graphs/
│   └── Data/
│
├── Research/
│   ├── equations.md
│   ├── assumptions.md
│   └── daily_log.md
│
└── README.md
```

Only include files that are actually present in the repository. Update this structure if the final folder organisation differs.

---

## 13. References

The theoretical background of this project is informed by established work on low-Reynolds-number locomotion, flagellar hydrodynamics and slender-body approximations.

1. G. I. Taylor, "Analysis of the Swimming of Microscopic Organisms," Proceedings of the Royal Society of London. Series A, Mathematical and Physical Sciences, 209(1099), 1951, pp. 447–461.

2. J. Gray and G. J. Hancock, "The Propulsion of Sea-Urchin Spermatozoa," Journal of Experimental Biology, 32, 1955, pp. 802–814.

3. J. Lighthill, "Flagellar Hydrodynamics," SIAM Review, 18(2), 1976, pp. 161–230.

4. E. Lauga and T. R. Powers, "The Hydrodynamics of Swimming Microorganisms," Reports on Progress in Physics, 72, 2009, 096601.

5. H. C. Berg, *E. coli in Motion*, Springer, 2004.

These references provide theoretical background. They should not be interpreted as sources of experimental results for MAG-01.

---

## 14. Author Contribution

This project was independently developed as an engineering modelling study.

The work includes:

- CAD development of the helical microrobot geometry.
- Parametric geometry implementation.
- Python implementation of hydrodynamic resistance calculations.
- Rotation–translation coupling analysis.
- Simplified magnetic actuation modelling.
- Numerical simulations and parameter studies.
- Numerical consistency checks.
- Technical documentation.

**Author:** Riya Joseph

**Project:** MAG-01 — 3D Helical Magnetic Microrobot Design and Viscous Locomotion Simulation

**Project type:** Independent computational engineering project

---

## 15. Project Status

| Work package | Status |
|---|---|
| CAD geometry development | Created |
| Parametric Python geometry | Implemented |
| Hydrodynamic resistance model | Implemented |
| Numerical convergence study | Completed |
| Force-free locomotion model | Implemented |
| Analytical magnetic step-out estimate | Implemented |
| Simplified phase-lag simulation | Implemented |
| Magnetic parameter study | Implemented |
| Numerical consistency checks | Implemented |
| Physical fabrication | Not completed |
| Experimental validation | Not completed |
| Biological testing | Not completed |

---

**MAG-01 is an independent computational investigation of helical microrobot geometry, viscous locomotion and simplified magnetic actuation. Its results are numerical model predictions and have not been experimentally validated.**
