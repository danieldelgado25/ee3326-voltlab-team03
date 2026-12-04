"""Team tests for voltlab.numerics."""

import numpy as np
import pytest

from voltlab.numerics import (
    solve_linear_system,
    stamp_resistor,
    rc_step_response,
    time_to_fraction,
    monte_carlo_divider,
)

#Author: Guiyu Chen
def test_solve_linear_system():
    """Test solve_linear_system."""
    A = np.array([[2,1],[1,3]])
    b = np.array([3,5])

    result = solve_linear_system(A, b)
    assert result == pytest.approx([0.8, 1.4])

#Author: Guiyu Chen
def test_solve_linear_system_singular():
    """Test that singular matrices raise ValueError."""
    A = np.array([[1,2],[2,4]])
    b = np.array([3,5])

    with pytest.raises(ValueError):
        solve_linear_system(A, b)

#Author: Guiyu Chen
def test_solve_linear_system_non_square():
    """Test that nonsquare matrices raise ValueError."""

    A = np.array([[1,2,3],[4,5,6]])
    b = np.array([3,5])
    with pytest.raises(ValueError):
        solve_linear_system(A, b)

#Author: Guiyu Chen
def test_stamp_resistor():
    """Test that resistor conductance is stamped correctly."""
    G = np.zeros((2,2))

    stamp_resistor(G, 1, 2, 100)
    stamp_resistor(G, 2, 0, 50)

    expected = np.array([[0.01, -0.01],[-0.01, 0.03]] )

    assert G == pytest.approx(expected)

#Author: Guiyu Chen
def test_rc_step_response():
    """Test RC step response at different times."""
    t = np.array([0, 0.001, 0.005])

    result = rc_step_response(t, 1000, 1e-6, 5)

    expected = np.array([0, 5 * (1 - np.exp(-1)), 5 * (1 - np.exp(-5))])
    assert result == pytest.approx(expected)

#Author: Guiyu Chen
def test_time_to_fraction():
    """Test finding the first time a voltage reaches a fraction."""
    t = np.array([0, 0.001, 0.002, 0.003])
    v = np.array([0, 3, 4, 4.8])

    result = time_to_fraction(t, v, 5)
    assert result == pytest.approx(0.002)
    result_never = time_to_fraction(t, v, 5, fraction = 1.5)
    assert np.isnan(result_never)

#Author: Guiyu Chen
def test_monte_carlo_divider():
    """Test Monte Carlo voltage divider simulations."""
    result = monte_carlo_divider(5, 1000, 1000, 5, n = 1000, seed = 0)

    assert result.shape == (1000,)

    low = 5 * 950 / (1050 + 950)
    high = 5 * 1050 / (950 + 1050)

    assert np.all(result >= low)
    assert np.all(result <= high)

    result_again = monte_carlo_divider(5, 1000, 1000, 5, n=1000, seed=0)

    assert result == pytest.approx(result_again)
