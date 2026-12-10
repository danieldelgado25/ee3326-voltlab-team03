# VoltLab — Object-Oriented DC Circuit Simulator

EE 3326 Final Group Project · Team 03

VoltLab reads circuit netlists, cleans them with Pandas, and solves resistive DC circuits with Modified Nodal Analysis using NumPy.

## Features

- **Unit-aware parsing:** turns values like `4.7k`, `2mA` and `12 V` into numbers (`basics.py`, Part A)
- **Resistor tools:** decodes color bands, rounds to the nearest E12 value and validates netlists with plain Python loops (`basics.py`, Part B)
- **Numerical core:** stamps each component into the MNA matrix and solves it with `np.linalg.solve`; also models RC step response and Monte Carlo tolerance (`numerics.py`, Part C)
- **Data pipeline:** cleans messy netlists (case, whitespace, comment rows, duplicates, invalid values, missing tolerances), decodes the resistor inventory and summarizes yield (`data_pipeline.py`, Part D)
- **Object-oriented model:** `Resistor`, `VoltageSource` and `CurrentSource` inherit from `Component`; a `Circuit` holds them and reports node voltages, branch currents and power (`models.py`, Part E)
- **Command-line interface:** list circuits, show node voltages and branch reports, with bad input handled (`cli.py`, Part F)

## Team

| Name | Role | GitHub |
|------|------|--------|
| Daniel Delgado | Project Manager / Integration Lead | @danieldelgado25 |
| Chase Fontenot | Data Engineer | @chasefontenot |
| Guiyu Chen | Numerical Methods Lead | @Ihavetotry |
| Grant Hambric | Software Architect (OOP Lead) | @GrantHambricTxSt |
| Clarissa Esquivel | Quality & Documentation Lead | @clarissaesquivel56-droid |

## Install

```bash
pip install -r requirements.txt
```

## Run

First run the notebook (`notebooks/EE3326_Final_Project_P2_VoltLab.ipynb`) once, which generates `data/netlists.csv`. Then, from the repository root:

```bash
PYTHONPATH=src python -m voltlab.cli
```

On Windows PowerShell, set the path first: `$env:PYTHONPATH="src"`, then run `python -m voltlab.cli`.

## Test

```bash
PYTHONPATH=src pytest -v
```

Latest run on `main`:

```text
============================= test session starts =============================
collecting ... collected 20 items

tests/test_basics.py::test_color_code_to_ohms_normal_and_edge PASSED     [  5%]
tests/test_basics.py::test_nearest_e12_boundary_and_tie PASSED           [ 10%]
tests/test_basics.py::test_validate_netlist_and_errors PASSED            [ 15%]
tests/test_basics.py::test_parse_si_value_normal_cases PASSED            [ 20%]
tests/test_basics.py::test_parse_si_value_rejects_invalid_text PASSED    [ 25%]
tests/test_basics.py::test_series_and_parallel_resistance PASSED         [ 30%]
tests/test_basics.py::test_voltage_divider_and_power PASSED              [ 35%]
tests/test_cli.py::test_solve_all_circuits_and_table_normal_case PASSED  [ 40%]
tests/test_cli.py::test_run_cli_handles_bad_input_edge_case PASSED       [ 45%]
tests/test_cli.py::test_solve_all_circuits_and_main_error_cases PASSED   [ 50%]
tests/test_data_pipeline.py::test_clean_netlist_invalid_and_duplicates PASSED [ 55%]
tests/test_models.py::test_polymorphism_stamp PASSED                     [ 60%]
tests/test_models.py::test_polymorphism_current PASSED                   [ 65%]
tests/test_numerics.py::test_solve_linear_system PASSED                  [ 70%]
tests/test_numerics.py::test_solve_linear_system_singular PASSED         [ 75%]
tests/test_numerics.py::test_solve_linear_system_non_square PASSED       [ 80%]
tests/test_numerics.py::test_stamp_resistor PASSED                       [ 85%]
tests/test_numerics.py::test_rc_step_response PASSED                     [ 90%]
tests/test_numerics.py::test_time_to_fraction PASSED                     [ 95%]
tests/test_numerics.py::test_monte_carlo_divider PASSED                  [100%]

============================= 20 passed in 0.58s ==============================
```

## Results

**Data cleaning:** the raw dataset has 5 circuits in 29 netlist rows. Cleaning leaves 26 valid rows: one comment row, one duplicate (C3 R4) and one invalid value (C5 RX = `abc`) are removed.

**Circuit C1 (12 V divider, 10 kΩ and 4.7 kΩ):** the solver gives V(2) = 3.837 V, matching the hand calculation. Power balances: V1 delivers 9.80 mW, and R1 (6.66 mW) plus R2 (3.13 mW) absorb the same amount.

**Monte Carlo tolerance:** with 5% resistors, 20,000 simulated C1 dividers spread from about 3.58 V to 4.10 V, and only 50.3% fall within ±2% of nominal.

![Monte Carlo histogram of C1 divider output voltages](docs/images/monte_carlo.png)

**RC step response:** a 1 kΩ, 1 µF circuit driven by 5 V reaches 63.2% of the source (3.16 V) after one time constant, τ = RC = 1 ms.

![RC step response curve](docs/images/rc_step_response.png)

## Video

_Link to be added._
