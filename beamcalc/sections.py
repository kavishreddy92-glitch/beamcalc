"""Cross-section properties and a simple bending-stress / serviceability check."""

import math


def rectangle(b: float, h: float) -> dict:
    """Solid rectangle, b = width, h = depth (m)."""
    I = b * h**3 / 12
    return {"A": b * h, "I": I, "c": h / 2, "Z": I / (h / 2)}


def circle(d: float) -> dict:
    I = math.pi * d**4 / 64
    return {"A": math.pi * d**2 / 4, "I": I, "c": d / 2, "Z": I / (d / 2)}


def i_section(b: float, h: float, tf: float, tw: float) -> dict:
    """Symmetric I-beam: flange width b, overall depth h, flange thickness tf, web thickness tw."""
    hw = h - 2 * tf
    I = (b * h**3 - (b - tw) * hw**3) / 12
    return {"A": 2 * b * tf + hw * tw, "I": I, "c": h / 2, "Z": I / (h / 2)}


MATERIALS = {
    # name: (E in Pa, allowable bending stress in Pa) — indicative values for learning only
    "steel": (200e9, 165e6),
    "concrete": (30e9, 10e6),
    "timber": (11e9, 8e6),
    "aluminium": (69e9, 95e6),
}


def check(summary: dict, section: dict, allowable_stress: float, length: float,
          deflection_limit: float = 360) -> dict:
    """Bending stress σ = M/Z and deflection against span/limit (e.g. L/360)."""
    sigma = abs(summary["max_moment_kNm"]) * 1e3 / section["Z"]
    d_allow_mm = length / deflection_limit * 1e3
    return {
        "max_bending_stress_MPa": sigma / 1e6,
        "allowable_stress_MPa": allowable_stress / 1e6,
        "stress_ok": sigma <= allowable_stress,
        "deflection_limit_mm": d_allow_mm,
        "deflection_ok": abs(summary["max_deflection_mm"]) <= d_allow_mm,
    }
