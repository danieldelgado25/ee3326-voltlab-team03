"""Parts B — helper functions, loops and decision making."""


DIGITS = {"black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
          "green": 5, "blue": 6, "violet": 7, "grey": 8, "white": 9}
MULTIPLIERS = {**{c: 10 ** d for c, d in DIGITS.items()}, "gold": 0.1, "silver": 0.01}
TOLERANCES = {"brown": 1.0, "red": 2.0, "gold": 5.0, "silver": 10.0}
E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]

# 1st function: color_code_to_ohms
def color_code_to_ohms(bands):
    """Decode a 3- or 4-band resistor colour code into (ohms, tolerance_pct)."""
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
    """Return the closest E12 standard resistor value."""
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



