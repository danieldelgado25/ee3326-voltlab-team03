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


import pytest   


# Author: Chase Fontenot
def test_parse_si_value_normal_cases():
    """Prefixes, units and spaces are all handled (normal case)."""
    assert parse_si_value("4.7k") == pytest.approx(4700)
    assert parse_si_value("2mA") == pytest.approx(0.002)
    assert parse_si_value("10 uF") == pytest.approx(1e-5)
    assert parse_si_value("1M") == pytest.approx(1e6)      # capital M = mega
    assert parse_si_value("1m") == pytest.approx(1e-3)     # small m = milli
    assert parse_si_value(5) == 5.0                        # numbers pass through


# Author: Chase Fontenot
def test_parse_si_value_rejects_invalid_text():
    """Text that is not a number raises ValueError (error case)."""
    for bad in ["abc", "", "k", "4.7x"]:
        with pytest.raises(ValueError):
            parse_si_value(bad)


# Author: Chase Fontenot
def test_series_and_parallel_resistance():
    """Normal, edge and error cases for series/parallel combinations."""
    assert series_resistance([100, 220, 330]) == pytest.approx(650)
    assert parallel_resistance([100, 100]) == pytest.approx(50)
    assert parallel_resistance([470]) == pytest.approx(470)   # edge: one resistor
    with pytest.raises(ValueError):
        series_resistance([])                                  # error: empty list
    with pytest.raises(ValueError):
        parallel_resistance([100, 0])                          # error: zero ohms


# Author: Chase Fontenot
def test_voltage_divider_and_power():
    """Divider formula and power from each pair of quantities."""
    assert voltage_divider(12, 10_000, 4_700) == pytest.approx(12 * 4.7 / 14.7)
    assert voltage_divider(5, 1, 1) == pytest.approx(2.5)
    assert power_w(voltage=5, current=0.1) == pytest.approx(0.5)
    assert power_w(voltage=10, resistance=100) == pytest.approx(1.0)
    assert power_w(current=0.02, resistance=1000) == pytest.approx(0.4)
    assert power_w(voltage=0, current=5) == 0               # edge: 0 V is valid
    with pytest.raises(ValueError):
        power_w(voltage=3)                                    # error: only one value


# Run the four tests and report the result
_pytest_a = [test_parse_si_value_normal_cases, test_parse_si_value_rejects_invalid_text,
             test_series_and_parallel_resistance, test_voltage_divider_and_power]
_passed = 0
for _t in _pytest_a:
    try:
        _t()
        print(f"PASSED  {_t.__name__}")
        _passed += 1
    except AssertionError as e:
        print(f"FAILED  {_t.__name__}  -> {e}")
    except Exception as e:
        print(f"ERROR   {_t.__name__}  -> {type(e).__name__}: {e}")
print(f"{_passed}/{len(_pytest_a)} pytest tests passed")

