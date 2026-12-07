"""Parts A and B — helper functions, loops and decision making."""
import math

# ---------------- Part A ----------------
SI_PREFIXES = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "m": 1e-3,
               "k": 1e3, "K": 1e3, "M": 1e6, "G": 1e9}
UNITS = ("ohm", "Ω", "V", "A", "F")


def parse_si_value(text):
    """Convert a number or a string such as '4.7k' or '2mA' to a float in base SI units."""
    # Plain numbers (but not bools) are returned directly as floats
    if isinstance(text, (int, float)) and not isinstance(text, bool):
        return float(text)
    s = str(text).replace(" ", "")
    # Remove ONE trailing unit, if present (and something is left in front of it)
    for unit in UNITS:
        if s.endswith(unit) and len(s) > len(unit):
            s = s[:-len(unit)]
            break
    # Last character may be an SI prefix
    multiplier = 1.0
    if s and s[-1] in SI_PREFIXES:
        multiplier = SI_PREFIXES[s[-1]]
        s = s[:-1]
    try:
        return float(s) * multiplier
    except ValueError:
        raise ValueError(f"cannot parse value {text!r}")


def series_resistance(resistances):
    """Return the equivalent resistance of resistors in series."""
    if len(resistances) == 0 or any(r <= 0 for r in resistances):
        raise ValueError("need at least one resistor and all values must be > 0")
    return float(sum(resistances))


def parallel_resistance(resistances):
    """Return the equivalent resistance of resistors in parallel."""
    if len(resistances) == 0 or any(r <= 0 for r in resistances):
        raise ValueError("need at least one resistor and all values must be > 0")
    return 1.0 / sum(1.0 / r for r in resistances)


def voltage_divider(v_in, r_top, r_bottom):
    """Return the output voltage across r_bottom."""
    return v_in * r_bottom / (r_top + r_bottom)


def power_w(voltage=None, current=None, resistance=None):
    """Return the power in watts from any two of voltage, current and resistance."""
    if voltage is not None and current is not None:
        return voltage * current
    elif voltage is not None and resistance is not None:
        return voltage ** 2 / resistance
    elif current is not None and resistance is not None:
        return current ** 2 * resistance
    else:
        raise ValueError("provide at least two of voltage, current and resistance")


# ---------------- Part B ----------------

DIGITS = {"black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
          "green": 5, "blue": 6, "violet": 7, "grey": 8, "white": 9}
MULTIPLIERS = {**{c: 10 ** d for c, d in DIGITS.items()}, "gold": 0.1, "silver": 0.01}
TOLERANCES = {"brown": 1.0, "red": 2.0, "gold": 5.0, "silver": 10.0}
E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]

# 1st function: color_code_to_ohms
def color_code_to_ohms(bands):
    """Decode a 3- or 4-band resistor colour code into (ohms, tolerance_pct).
    
    Parameters
    ----------
    bands : str
          Hyphen-separated color names (e.g., "Yellow-Violet-Red-Gold").
          Case-insensitive and ignore leading/trailing whitespace around bands
    Returns
    -------
    tuple[float, float]
          A tuple of (ohms, tolerance_pct), where tolerance_pct defaults to 20.0 for 3-band resistors.
    Raises
    ------
    ValueError
          If the band count is not 3 or 4, of if any color name is invalid.
    """
   
    colors = [c.strip().lower() for c in bands.split("-")]

    if len(colors) not in (3, 4):
        raise ValueError(f"Expected 3 or 4 bands, got {len(colors)}")

    if colors[0] not in DIGITS or colors[1] not in DIGITS or colors[2] not in MULTIPLIERS:
        raise ValueError(f"Invalid digit or multiplier color in {bands!r}")

    ohms = (DIGITS[colors[0]] * 10 + DIGITS[colors[1]]) * MULTIPLIERS[colors[2]]

    if len(colors) == 3:
        tolerance = 20.0
    else:
        if colors[3] not in TOLERANCES:
            raise ValueError(f"Invalid tolerance color {colors[3]!r}")
        tolerance = TOLERANCES[colors[3]]

    return (ohms, tolerance)



# 2nd function: nearest_e12(value)
def nearest_e12(value):
    """Return the closest E12 standard resistor value.
    Searches the decade containing `value` as well as its two neighboring
    decades. Breaks ties by choosing the smaller standard value.

    Parameters
    ----------
    value : float
        Target resistance in ohms (must be strictly positive).
    Returns
    -------
    float
        The nearest E12 standard value in ohms, rounded to 9 decimal places.
    Raises
    ------
    ValueError
        If `value` is less than or equal to 0.
    """ 
          
    if value <= 0:
        raise ValueError("Resistor value must be positive")

    decade = math.floor(math.log10(value))
    best = None

    for d in (decade - 1, decade, decade + 1):
        for base in E12:
            candidate = base * (10 ** d)
            if best is None or abs(candidate - value) < abs(best - value):
                best = candidate

    return round(best, 9)



# 3rd function: validate_netlist(rows)
def validate_netlist(rows):
    """Return a list of human-readable problems found in a netlist (empty list = OK).
    Checks each component for duplicate names, valid types ('R', 'V', 'I'),
    distinct terminal nodes, positive resistance values, and verifies that
    at least one component connects to ground (node 0).
    
    Parameters
    ----------
    rows : list[dict]
        List of component dictionaries containing keys 'name', 'type',
        'node_pos', 'node_neg', and 'value'.
    Returns
    -------
    list[str]
        List of error descriptions (empty list if the netlist is valid).
    """
   
    errors = []
    seen = set()
    has_ground = False

    for row in rows:
        name = row["name"]
        if name in seen:
            errors.append(f"{name}: duplicates component name")
        seen.add(name)

        if row["type"] not in ("R", "V", "I"):
            errors.append(f"{name}: unknown component type {row['type']!r}")

        if row["node_pos"] == row["node_neg"]:
            errors.append(f"{name}: both terminals on the same node")

        if row["type"] == "R" and row["value"] <= 0:
            errors.append(f"{name}: resistor value must be positive")

        if row["node_pos"] == 0 or row["node_neg"] == 0:
            has_ground = True

    if not has_ground:
        errors.append("no ground (node 0) in circuit")

    return errors
