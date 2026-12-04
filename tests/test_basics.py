"""Team tests for voltlab.basics."""
import pytest
from voltlab.basics import color_code_to_ohms, nearest_e12, validate_netlist


# Author: Clarissa Esquivel
def test_color_code_to_ohms_normal_and_edge():
    # Normal case: standard 4-band resistor
    ohms, tol = color_code_to_ohms("yellow-violet-red-gold")
    assert abs(ohms - 4700.0) < 1e-9
    assert tol == 5.0

    # Edge case: 3-band resistor (defaults to 20.0% tolerance) + uppercase/spaces
    ohms_3, tol_3 = color_code_to_ohms(" Green-Blue-Orange ")
    assert abs(ohms_3 - 56000.0) < 1e-9
    assert tol_3 == 20.0


# Author: Clarissa Esquivel
def test_nearest_e12_boundary_and_tie():
    # Edge case 1: boundary crossing a decade (95 is closer to 100 than 82)
    assert abs(nearest_e12(95) - 100.0) < 1e-9

    # Edge case 2: exact midpoint tie between 100 and 120 must pick the smaller value (100)
    assert abs(nearest_e12(110) - 100.0) < 1e-9


# Author: Clarissa Esquivel
def test_validate_netlist_and_errors():
    # Normal case: valid grounded circuit returns an empty list
    valid_rows = [
        {"name": "V1", "type": "V", "node_pos": 1, "node_neg": 0, "value": 5.0},
        {"name": "R1", "type": "R", "node_pos": 1, "node_neg": 0, "value": 1000.0},
    ]
    assert validate_netlist(valid_rows) == []

    # Error cases: invalid inputs raise ValueError in Part B helpers
    with pytest.raises(ValueError):
        color_code_to_ohms("pink-black-red-gold")

    with pytest.raises(ValueError):
        nearest_e12(0)
