"""
Computation engine for the Civilization Probability Calculator.
"""

import math
from layers import LAYERS


def build_flat_factors():
    """Flatten all factors into a list of (layer_idx, factor_idx, key, desc, lo, mid, hi, is_log)."""
    flat = []
    for li, layer in enumerate(LAYERS):
        for fi, f in enumerate(layer["factors"]):
            key, desc, lo, mid, hi, is_log = f
            flat.append((li, fi, key, desc, lo, mid, hi, is_log))
    return flat


def preset_values(scenario):
    """Return a values dict for a given scenario. 0=pessimistic, 1=best, 2=optimistic."""
    vals = {}
    for layer in LAYERS:
        for f in layer["factors"]:
            vals[f[0]] = f[2 + scenario]
    return vals


def compute(values):
    """Compute results from a values dict.

    Returns (candidate_stars, per_star_prob, expected, layer_probs).
    """
    candidate_stars = None
    per_star_prob = 1.0
    layer_probs = []
    for layer in LAYERS:
        product = 1.0
        for f in layer["factors"]:
            product *= values[f[0]]
        layer_probs.append(product)
        if layer.get("is_count"):
            candidate_stars = product
        else:
            per_star_prob *= product
    expected = candidate_stars * per_star_prob
    return candidate_stars, per_star_prob, expected, layer_probs


def bar_position(val, lo, hi, is_log, width):
    """Return how many cells to fill in a bar of given width."""
    if is_log:
        if val <= 0 or lo <= 0 or hi <= 0:
            return 0
        log_lo, log_hi, log_val = math.log10(lo), math.log10(hi), math.log10(val)
        if log_hi == log_lo:
            return width // 2
        t = (log_val - log_lo) / (log_hi - log_lo)
    else:
        if hi == lo:
            return width // 2
        t = (val - lo) / (hi - lo)
    t = max(0.0, min(1.0, t))
    return max(0, min(width, int(t * width)))


def step_value(val, lo, hi, is_log, direction):
    """Nudge a value up (direction=1) or down (direction=-1)."""
    if is_log:
        if val <= 0:
            val = lo
        log_val = math.log10(val)
        log_lo = math.log10(lo) if lo > 0 else -40
        log_hi = math.log10(hi)
        step = max(0.5, (log_hi - log_lo) / 40)
        log_val += step * direction
        log_val = max(log_lo, min(log_hi, log_val))
        return 10 ** log_val
    else:
        step = max(0.005, (hi - lo) / 40)
        val += step * direction
        return max(lo, min(hi, val))
