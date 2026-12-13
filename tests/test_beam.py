"""Check the numerical results against closed-form textbook formulas."""

import math
import numpy as np
from beamcalc import Beam

E, I, L = 200e9, 8.0e-5, 6.0
EI = E * I


def close(a, b, rel=1e-3):
    return math.isclose(a, b, rel_tol=rel)


def test_simply_supported_central_point_load():
    P = 10.0
    b = Beam(L, E=E, I=I).add_point_load(P, L / 2)
    s = b.summary()
    assert close(s["reactions"]["R_A"], P / 2)
    assert close(s["max_moment_kNm"], P * L / 4)
    assert close(abs(s["max_deflection_mm"]), P * 1e3 * L**3 / (48 * EI) * 1e3)


def test_simply_supported_full_udl():
    w = 5.0
    b = Beam(L, E=E, I=I).add_udl(w)
    s = b.summary()
    assert close(s["max_moment_kNm"], w * L**2 / 8)
    assert close(abs(s["max_deflection_mm"]), 5 * w * 1e3 * L**4 / (384 * EI) * 1e3)


def test_cantilever_end_point_load():
    P = 10.0
    b = Beam(L, "cantilever", E=E, I=I).add_point_load(P, L)
    s = b.summary()
    assert close(s["reactions"]["M_A"], -P * L)
    assert close(abs(s["max_deflection_mm"]), P * 1e3 * L**3 / (3 * EI) * 1e3)


def test_cantilever_udl():
    w = 4.0
    b = Beam(L, "cantilever", E=E, I=I).add_udl(w)
    s = b.summary()
    assert close(abs(s["max_deflection_mm"]), w * 1e3 * L**4 / (8 * EI) * 1e3)


def test_offset_point_load_reactions():
    b = Beam(10).add_point_load(30, 3)
    r = b.reactions()
    assert close(r["R_A"], 21) and close(r["R_B"], 9)


def test_moment_is_zero_at_simple_supports():
    b = Beam(L).add_point_load(12, 1.5).add_udl(3, 2, 5)
    assert abs(b.moment(np.array([0.0]))[0]) < 1e-9
    assert abs(b.moment(np.array([L]))[0]) < 1e-9
