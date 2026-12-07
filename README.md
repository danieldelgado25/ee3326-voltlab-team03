# VoltLab — Object-Oriented DC Circuit Simulator

EE 3326 Final Group Project · Group 3

VoltLab reads circuit netlists, cleans them with Pandas, and solves resistive DC circuits with Modified Nodal Analysis using NumPy.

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

```bash
PYTHONPATH=src python -m voltlab.cli
```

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

_To be added._

## Video

_Link to be added._
