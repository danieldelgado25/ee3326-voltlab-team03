"""Part C — numerical methods with NumPy."""

import numpy as np

def solve_linear_system(A, b):
    """Solve A x = b and return x as a NumPy array."""

    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)

    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError("A must be a square matrix")

    if b.ndim not in (1, 2) or b.shape[0] != A.shape[0]:
        raise ValueError("Incompatible dimensions between A and b")

    try:
        return np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        raise ValueError("Singular Matrix")


def stamp_resistor(G, node_a, node_b, ohms):
    """Add the conductance stamp of a resistor between node_a and node_b to G (in place)."""
    g = 1.0 / ohms
    if node_a != 0:
        G[node_a - 1, node_a - 1] += g

    if node_b != 0:
        G[node_b - 1, node_b - 1] += g

    if node_a != 0 and node_b != 0:
        G[node_a - 1, node_b - 1] -= g
        G[node_b - 1, node_a - 1] -= g
    return G

def rc_step_response(t, r, c, v_source, v0=0.0):
    """Return the capacitor voltage of an RC circuit at the times in t."""
    t = np.asarray(t, dtype = float)

    return v_source + (v0 - v_source) * np.exp(-t / (r * c))

def time_to_fraction(t, v, v_final, fraction=0.632):
    """Return the first time at which v reaches fraction * v_final (np.nan if never)."""

    mask = np.asarray(v, dtype = float) >= fraction * v_final

    if not mask.any():
        return np.nan

    return float(np.asarray(t, dtype = float)[np.argmax(mask)])

def monte_carlo_divider(v_in, r_top, r_bottom, tol_pct, n=10_000, seed=0):
    """Return n Monte Carlo samples of a divider's output voltage with toleranced resistors."""

    rng = np.random.default_rng(seed)
    tol = tol_pct / 100.0
    rt = r_top * (1 + rng.uniform(-tol, tol, n))
    rb = r_bottom * (1 + rng.uniform(-tol, tol, n))
    return v_in * rb / (rt + rb)