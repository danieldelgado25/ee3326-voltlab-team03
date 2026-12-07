"""Part D — data pipeline with Pandas."""
import numpy as np
import pandas as pd

from voltlab.basics import color_code_to_ohms, parse_si_value


# Reads the CSV Columns
def load_netlists(path):
    """Read the netlist CSV with every column as text."""
    return pd.read_csv(path, dtype=str)

# This function was already done
def _try_parse(text):
    """Return parse_si_value(text) or NaN if the text is not a valid value."""
    try:
        return parse_si_value(text)
    except (ValueError, TypeError):
        return np.nan

# Creates table of the columns created
def clean_netlist(df):
    """Return a cleaned copy of the netlist table (see the table above)."""
    out = df.copy()
    for col in out.columns: out[col] = out[col].map(lambda x: x.strip() if isinstance(x, str) else x)
    out = out[~out["circuit_id"].str.startswith("#")].copy()
    out["type"] = out["type"].str.upper();   out = out.drop_duplicates()
    out["node_pos"] = pd.to_numeric(out["node_pos"]).astype(int)
    out["node_neg"] = pd.to_numeric(out["node_neg"]).astype(int)
    out["value"] = out["value"].map(_try_parse).astype(float); out = out.dropna(subset=["value"])
    tol = pd.to_numeric(out["tolerance_pct"], errors="coerce")
    default = np.where(out["type"] == "R", 5.0, 0.0)
    out["tolerance_pct"] = tol.fillna(pd.Series(default, index=out.index)).astype(float)
    return out.reset_index(drop=True)


# Outputs a Summary of the circuit
def netlist_summary(clean):
    """Return the number of components, resistors, sources and nodes of each circuit."""
    tmp = clean.assign(is_r=clean["type"].eq("R"), is_src=clean["type"].isin(["V", "I"]), max_node=clean[["node_pos", "node_neg"]].max(axis=1))
    return tmp.groupby("circuit_id").agg(n_components=("name", "count"), n_resistors=("is_r", "sum"),n_sources=("is_src", "sum"), n_nodes=("max_node", "max"))

# Output data for resistors in inventory
def decode_inventory(inv):
    """Return the inventory with decoded resistance, tolerance and stock value."""
    out = inv.copy()
    decoded = out["bands"].map(color_code_to_ohms)
    out["ohms"] = [d[0] for d in decoded]; out["tolerance_pct"] = [d[1] for d in decoded]
    out["stock_value_usd"] = out["quantity"] * out["unit_cost_usd"]
    return out
    

# Checks if required resistors are in the inventory
def check_inventory(clean, inventory):
    """Return, for every resistor in the netlists, how many matching parts are in stock."""
    stock = inventory.assign(key=inventory["ohms"].round(6)).groupby("key", as_index=False)["quantity"].sum()
    res = clean[clean["type"] == "R"].assign(key=lambda d: d["value"].round(6))
    merged = res.merge(stock, on="key", how="left")
    merged["quantity"] = merged["quantity"].fillna(0).astype(int); merged["in_stock"] = merged["quantity"] > 0
    return merged[["circuit_id", "name", "value", "quantity", "in_stock"]]

# outputs the results of the simulation in table format
def monte_carlo_table(samples, spec_low, spec_high):
    """Summarize Monte Carlo samples (dict label -> array) and the manufacturing yield."""
    rows = {}
    for label, s in samples.items():
        s = np.asarray(s, dtype=float)
        rows[label] = {"mean": s.mean(), "std": s.std(), "min": s.min(), "max": s.max(), "yield_pct": 100.0* np.mean((s >= spec_low) & (s <= spec_high))}
    return pd.DataFrame.from_dict(rows, orient="index")
