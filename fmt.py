"""
Number formatting utilities for the Civilization Probability Calculator.
"""

import math

SUPERSCRIPTS = str.maketrans(
    "0123456789-",
    "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b",
)


def fmt(x):
    """Format a number for display — plain for small values, scientific for large/tiny."""
    if x == 0:
        return "0"
    try:
        exp = math.floor(math.log10(abs(x)))
    except ValueError:
        return "0"
    if -2 <= exp <= 5:
        if abs(x) >= 1 and x == int(x):
            return f"{int(x):,}"
        if abs(x) >= 1:
            return f"{x:,.2f}"
        return f"{x:.4g}"
    mantissa = x / 10**exp
    sup = str(exp).translate(SUPERSCRIPTS)
    return f"{mantissa:.2f} x 10{sup}"


def fmt_pct(x):
    """Format as percentage or scientific notation."""
    if x >= 0.01:
        return f"{x*100:.1f}%"
    return fmt(x)


def fmt_log(x):
    """Format log10 of a number."""
    if x > 0:
        return f"{math.log10(x):.1f}"
    return "-inf"
