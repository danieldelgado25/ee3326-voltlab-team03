"""Team tests for voltlab.models."""




import numpy as np
import pytest

from voltlab.models import Circuit, Resistor, CurrentSource


# Author: Grant Hambric
"""
Polymorphism for stamp() function in Part E

Checks that the result when two different objects are passed 
"""
def test_polymorphism_stamp():
    resistor = Resistor("R1", 1, 0, 1000)
    source = CurrentSource("I1", 1, 0, 0.002)

    A_r = np.zeros((1, 1))
    z_r = np.zeros(1)

    A_i = np.zeros((1, 1))
    z_i = np.zeros(1)

    # Same method, different objects
    resistor.stamp(A_r, z_r, 1)
    source.stamp(A_i, z_i, 1)

    # Resistor modifies conductance matrix
    assert A_r[0, 0] == pytest.approx(0.001)
    assert z_r[0] == 0

    # Current source modifies source vector
    assert A_i[0, 0] == 0
    assert z_i[0] == pytest.approx(0.002)


# Author: Grant Hambric
"""
Polymorphism test for current method
Uses two different objects to check the result
"""
def test_polymorphism_current():
    circuit = Circuit("test")

    resistor = Resistor("R1", 1, 0, 1000)
    source = CurrentSource("I1", 1, 0, 0.002)

    circuit.add(resistor)
    circuit.add(source)
    circuit.solve()

    # Same method, different objects
    resistor_current = resistor.current(circuit)
    source_current = source.current(circuit)

    assert resistor_current == pytest.approx(0.002)
    assert source_current == pytest.approx(-0.002)

# Author: Grant Hambric
"""
Tests that the Resistor class rejects an invalid resistance value.
A resistor with zero resistance should raise a ValueError instead
of being added as a normal resistor.
"""

def test_resistor_rejects_zero_resistance():
    with pytest.raises(ValueError):
        Resistor("R1", 1, 0, 0)

# Author: Grant Hambric
"""
Tests that Circuit.solve() correctly solves a simple circuit.
A 10 V source connected across a 1 kOhm resistor should produce
10 V at node 1 and 10 mA through the resistor.
"""
def test_simple_circuit_solution():
    circuit = Circuit("simple")

    circuit.add(VoltageSource("V1", 1, 0, 10))
    circuit.add(Resistor("R1", 1, 0, 1000))

    circuit.solve()

    assert circuit.voltage(1) == pytest.approx(10.0)

    resistor = circuit["R1"]
    assert resistor.current(circuit) == pytest.approx(0.01)