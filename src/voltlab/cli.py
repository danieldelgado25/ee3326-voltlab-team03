"""Part F — integration, report and command-line interface."""
import sys
from pathlib import Path

import pandas as pd

from voltlab.data_pipeline import clean_netlist, load_netlists
from voltlab.models import Circuit, Resistor


def solve_all_circuits(clean_df):
    """Build and solve every circuit in the cleaned netlist."""
    # Build each circuit from its rows, solve it, and store it by id (sorted for a stable order)
    circuits = {}
    for cid in sorted(clean_df["circuit_id"].unique()):
        circuit = Circuit.from_netlist(clean_df, cid)
        circuit.solve()
        circuits[cid] = circuit
    return circuits


def circuit_table(circuits):
    """Return one summary row per solved circuit."""
    rows = {}
    for cid, c in circuits.items():
        rows[cid] = {
            "n_components": len(c),
            "n_nodes": c.n_nodes,
            "max_voltage": max(c.node_voltages.values()),
            # Only resistors absorb power; sources are excluded (polymorphic power())
            "resistor_power_w": sum(r.power(c) for r in c.components.values() if isinstance(r, Resistor)),
        }
    table = pd.DataFrame.from_dict(rows, orient="index")
    table.index.name = "circuit_id"
    return table


def run_cli(circuits, input_func=input):
    """Menu-driven interface to VoltLab. Returns the list of menu choices entered."""
    history = []
    while True:
        print("\n1) List circuits  2) Branch report  3) Node voltages  q) Quit")
        choice = input_func("Choice: ").strip().lower()
        history.append(choice)  # record menu choices only, not circuit ids

        if choice == "1":
            for cid, c in circuits.items():
                print(f"{cid}: {len(c)} components, {c.n_nodes} nodes")
        elif choice in ("2", "3"):
            cid = input_func("Circuit id: ").strip().upper()
            if cid not in circuits:
                print(f"Unknown circuit id {cid!r}")
                continue
            if choice == "2":
                print(circuits[cid].branch_report())
            else:
                for node, volts in circuits[cid].node_voltages.items():
                    print(f"  V({node}) = {volts:.6g} V")
        elif choice == "q":
            return history
        else:
            print("Invalid choice")


def main(path="data/netlists.csv"):
    """Load and solve the netlists, then start the interactive menu."""
    if not Path(path).exists():
        print(f"Netlist file not found: {path}. Run the notebook first to generate the dataset.")
        return 1
    run_cli(solve_all_circuits(clean_netlist(load_netlists(path))))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
