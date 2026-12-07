"""Part E — object-oriented circuit model."""
from abc import ABC, abstractmethod

import numpy as np
import pandas as pd

from voltlab.numerics import solve_linear_system, stamp_resistor


class Component(ABC):
    """Abstract two-terminal circuit element."""

    # Constructor Method for Parent Class
    def __init__(self, name, node_pos, node_neg, value):
    
        # HINT ── validate, then store:
        #   if node_pos == node_neg: raise ValueError(...);  if node_pos < 0 or node_neg < 0: raise ValueError(...)
        #   self.name = name; self.node_pos = int(node_pos); self.node_neg = int(node_neg); self.value = float(value)
        # YOUR CODE HERE

        # Checking for errors based on hint
        if node_pos == node_neg:
            raise ValueError("Component connections cannot be on the same node.")
        
        if node_pos < 0 or node_neg < 0:
            raise ValueError("Node numbers cannot be negative.")

        # Value assignments to attributes for instance, but ensures type enforcement
        self.name = name
        self.node_pos = int(node_pos)
        self.node_neg = int(node_neg)
        self.value = float(value)


    @abstractmethod
    def stamp(self, A, z, n_nodes):
        """Add this component's contribution to the MNA matrix A and vector z."""
        # Passes this method onto child classes
        pass

    @abstractmethod
    def current(self, circuit):
        """Return the current through the component from node_pos to node_neg (A)."""
        # Passes this method onto child classes
        pass

    def voltage_drop(self, circuit):
        """Return V(node_pos) - V(node_neg) in volts."""
        # HINT ── return circuit.voltage(self.node_pos) - circuit.voltage(self.node_neg)
        # YOUR CODE HERE
        # Implements voltage drop for family: voltage coming of one side minus the other
        return circuit.voltage(self.node_pos) - circuit.voltage(self.node_neg)
        

    def power(self, circuit):
        """Return the power absorbed by the component (W); negative means delivering."""
        # HINT ── return self.voltage_drop(circuit) * self.current(circuit)
        #   (self.current is the SUBCLASS method — polymorphism)
        # YOUR CODE HERE
        # implements calculation of power for family: p=vi
        return self.voltage_drop(circuit) * self.current(circuit)
        

    def __repr__(self):
        # HINT ── return f"{type(self).__name__}({self.name!r}, {self.node_pos}, {self.node_neg}, {self.value})"
        # YOUR CODE HERE
        # representation of the instance of the class
        return f"{type(self).__name__}({self.name!r}, {self.node_pos}, {self.node_neg}, {self.value})"
        

# Child Class of Component class for Resistor object
class Resistor(Component):
    """Linear resistor."""

    # Constructor Method for resistor
    def __init__(self, name, node_pos, node_neg, ohms, tolerance_pct=5.0):
        # HINT ── if ohms <= 0: raise ValueError(...)
        #   super().__init__(name, node_pos, node_neg, ohms); self.tolerance_pct = tolerance_pct
        # YOUR CODE HERE
        if ohms <= 0:
            raise ValueError("Resistance cannot be negative")
        super().__init__(name, node_pos, node_neg, ohms)
        self.tolerance_pct = tolerance_pct

    # Adding resistor value to matrix
    def stamp(self, A, z, n_nodes):
        # HINT ── reuse Part C: stamp_resistor(A, self.node_pos, self.node_neg, self.value)
        # YOUR CODE HERE
        stamp_resistor(A, self.node_pos, self.node_neg, self.value)
        

    # Calculating current for linear resistor
    def current(self, circuit):
        # HINT ── Ohm's law: return self.voltage_drop(circuit) / self.value
        # YOUR CODE HERE

        # I = V / R
        return self.voltage_drop(circuit) / self.value
        


class VoltageSource(Component):
    """Ideal independent DC voltage source.

    PROVIDED — a complete worked example of a Component subclass. Read it; do not change it.
    """

    def __init__(self, name, node_pos, node_neg, volts):
        super().__init__(name, node_pos, node_neg, volts)
        self.branch_index = None

    def stamp(self, A, z, n_nodes):
        j = n_nodes + self.branch_index
        if self.node_pos != 0:
            A[self.node_pos - 1, j] += 1
            A[j, self.node_pos - 1] += 1
        if self.node_neg != 0:
            A[self.node_neg - 1, j] -= 1
            A[j, self.node_neg - 1] -= 1
        z[j] = self.value

    def current(self, circuit):
        return circuit.source_currents[self.name]


class CurrentSource(Component):
    """Ideal independent DC current source pushing `value` amps into node_pos."""

    def stamp(self, A, z, n_nodes):
        # HINT ── the source pushes self.value amps INTO node_pos and OUT of node_neg (skip ground):
        #   if self.node_pos != 0: z[self.node_pos - 1] += self.value
        #   if self.node_neg != 0: z[self.node_neg - 1] -= self.value
        # YOUR CODE HERE

        if self.node_pos != 0: z[self.node_pos - 1] += self.value
        if self.node_neg != 0: z[self.node_neg - 1] -= self.value

    def current(self, circuit):
        # HINT ── current from node_pos to node_neg THROUGH the source is opposite to the pushed current:
        #   return -self.value
        # YOUR CODE HERE

        # Current is the current provided by source
        return -self.value
        


class Circuit:
    """A collection of components that can be solved with Modified Nodal Analysis."""

    def __init__(self, name):
        # HINT ── self.name = name; self.components = {}   (dict: name -> Component)
        #   self.node_voltages = None; self.source_currents = None
        # YOUR CODE HERE

        self.name = name
        self.components = {}
        self.node_voltages = None
        self.source_currents = None
        

    def add(self, component):
        # HINT ── if not isinstance(component, Component): raise TypeError(...)
        #   if component.name in self.components: raise ValueError(...)
        #   self.components[component.name] = component; return self
        # YOUR CODE HERE

        # Component is not of type that can be added
        if not isinstance(component, Component):
            raise TypeError("The component that was attempted to be added was not of Component Class family")
        
        # Component already added
        if component.name in self.components:
            raise ValueError("Component is already added")

        self.components[component.name] = component
        return self

    # returns number of components in circuit
    def __len__(self):
        # HINT ── return len(self.components)
        # YOUR CODE HERE

        return len(self.components)

    # Checks if it contains the component based on name
    def __contains__(self, name):
        # HINT ── return name in self.components
        # YOUR CODE HERE

        return name in self.components

    # Getter method that returns that instance named
    def __getitem__(self, name):
        # HINT ── return self.components[name]
        # YOUR CODE HERE

        return self.components[name]


    @property
    def n_nodes(self):
        # HINT ── the largest node number used by any component:
        #   return max(max(c.node_pos, c.node_neg) for c in self.components.values())
        # YOUR CODE HERE

        
        return max(max(c.node_pos, c.node_neg) for c in self.components.values())

    def solve(self):
        """Solve the circuit and return a dict node -> voltage (including ground)."""
        # HINT ── step by step:
        #   1. n = self.n_nodes
        #   2. sources = [c for c in self.components.values() if isinstance(c, VoltageSource)]
        #      for k, src in enumerate(sources): src.branch_index = k
        #   3. size = n + len(sources); A = np.zeros((size, size)); z = np.zeros(size)
        #   4. for comp in self.components.values(): comp.stamp(A, z, n)        <- polymorphism
        #   5. x = solve_linear_system(A, z)
        #   6. self.node_voltages = {0: 0.0}, then for k in range(n): self.node_voltages[k + 1] = float(x[k])
        #   7. self.source_currents = {src.name: float(x[n + src.branch_index]) for src in sources}
        #   8. return self.node_voltages
        # YOUR CODE HERE

        n = self.n_nodes
        sources = [c for c in self.components.values() if isinstance(c, VoltageSource)]
        for k, src in enumerate(sources):
            src.branch_index = k
        size = n + len(sources)
        A = np.zeros((size, size))
        z = np.zeros(size)
        for comp in self.components.values():
            comp.stamp(A, z, n)
        x = solve_linear_system(A, z)
        self.node_voltages = {0:0.0}
        for k in range(n):
            self.node_voltages[k+1] = float(x[k])
        self.source_currents = {
            src.name: float(x[n + src.branch_index]) 
            for src in sources
            }
        return self.node_voltages


    def voltage(self, node):
        # HINT ── if self.node_voltages is None: raise RuntimeError("call solve() first")
        #   return self.node_voltages[node]
        # YOUR CODE HERE
        if self.node_voltages is None:
            raise RuntimeError("Call solve() first")
        return self.node_voltages[node]

    def branch_report(self):
        # HINT ── one dict per component, then a DataFrame:
        #   rows = [{"name": c.name, "type": type(c).__name__, "voltage_drop": c.voltage_drop(self),
        #            "current_a": c.current(self), "power_w": c.power(self)} for c in self.components.values()]
        #   return pd.DataFrame(rows)
        # YOUR CODE HERE

        rows = [{"name": c.name, "type": type(c).__name__, "voltage_drop": c.voltage_drop(self), "current_a": c.current(self), 
        "power_w": c.power(self)} for c in self.components.values()]
        return pd.DataFrame(rows)


    @classmethod
    def from_netlist(cls, clean_df, circuit_id):
        # HINT ── a "factory": choose the class from the type letter
        #   1. factory = {"R": Resistor, "V": VoltageSource, "I": CurrentSource}; circuit = cls(circuit_id)
        #   2. rows = clean_df[clean_df["circuit_id"] == circuit_id]; if rows.empty: raise ValueError(...)
        #   3. for _, r in rows.iterrows():
        #          if r["type"] == "R": comp = Resistor(r["name"], r["node_pos"], r["node_neg"], r["value"], r["tolerance_pct"])
        #          else: comp = factory[r["type"]](r["name"], r["node_pos"], r["node_neg"], r["value"])
        #          circuit.add(comp)
        #   4. return circuit
        # YOUR CODE HERE
        factory = {"R": Resistor, "V": VoltageSource, "I": CurrentSource}
        circuit = cls(circuit_id)
        rows = clean_df[clean_df["circuit_id"] == circuit_id]
        if rows.empty:
            raise ValueError("Row is Empty")
        
        for _, r in rows.iterrows():
            if r["type"] == "R": 
                comp = Resistor(
                    r["name"], 
                    r["node_pos"], 
                    r["node_neg"], 
                    r["value"], 
                    r["tolerance_pct"])
            else: comp = factory[r["type"]](r["name"], r["node_pos"], r["node_neg"], r["value"])
            circuit.add(comp)
        return circuit
