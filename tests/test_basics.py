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


