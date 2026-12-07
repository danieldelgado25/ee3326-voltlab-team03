"""Team tests for voltlab.cli (Part F)."""
import pandas as pd
import pytest

from voltlab.cli import circuit_table, main, run_cli, solve_all_circuits
from voltlab.data_pipeline import clean_netlist


def _netlist():
    """Small hand-made netlist: a 12 V divider (D1) and a current source into a resistor (I1)."""
    raw = pd.DataFrame({
        "circuit_id": ["D1", "D1", "D1", "I1", "I1"],
        "name": ["V1", "R1", "R2", "I1", "R1"],
        "type": ["V", "R", "R", "I", "R"],
        "node_pos": ["1", "1", "2", "1", "1"],
        "node_neg": ["0", "2", "0", "0", "0"],
        "value": ["12V", "1k", "2k", "2mA", "1k"],
        "tolerance_pct": [None, None, None, None, None],
    })
    return clean_netlist(raw)


def _scripted(answers):
    """Replace the keyboard with a list of pre-written answers."""
    it = iter(answers)
    return lambda prompt="": next(it)


# Author: Daniel Delgado
def test_solve_all_circuits_and_table_normal_case():
    circuits = solve_all_circuits(_netlist())

    # Every circuit is built and solved
    assert sorted(circuits) == ["D1", "I1"]
    assert circuits["D1"].voltage(2) == pytest.approx(8.0)   # 12 V * 2k / (1k + 2k)
    assert circuits["I1"].voltage(1) == pytest.approx(2.0)   # 2 mA * 1k

    table = circuit_table(circuits)
    assert list(table.columns) == ["n_components", "n_nodes", "max_voltage", "resistor_power_w"]
    assert table.loc["D1", "n_components"] == 3
    assert table.loc["D1", "max_voltage"] == pytest.approx(12.0)
    assert table.loc["D1", "resistor_power_w"] == pytest.approx(12 ** 2 / 3000)


# Author: Daniel Delgado
def test_run_cli_handles_bad_input_edge_case(capsys):
    circuits = solve_all_circuits(_netlist())

    # Lower-case id is accepted, unknown id and unknown choice do not crash
    history = run_cli(circuits, input_func=_scripted(["3", "d1", "2", "X9", "z", "q"]))

    assert history == ["3", "2", "z", "q"]   # menu choices only, not the circuit ids
    out = capsys.readouterr().out
    assert "V(2) = 8 V" in out
    assert "Unknown circuit id" in out
    assert "Invalid choice" in out


# Author: Daniel Delgado
def test_solve_all_circuits_and_main_error_cases(tmp_path):
    # Two different components with the same name in one circuit are rejected
    bad = _netlist()
    bad.loc[bad["name"] == "R2", "name"] = "R1"
    with pytest.raises(ValueError):
        solve_all_circuits(bad)

    # A missing netlist file returns exit code 1 instead of crashing
    assert main(str(tmp_path / "missing.csv")) == 1
