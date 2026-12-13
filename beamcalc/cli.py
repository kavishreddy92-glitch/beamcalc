"""Command-line interface.

Example:
    python -m beamcalc --length 6 --point 20@2 --udl 5@0-6 --section rect 0.2 0.4 --material timber --plot out.png
"""

import argparse
from .beam import Beam
from . import sections
from .plot import plot_beam


def _point(s):
    P, x = s.split("@")
    return float(P), float(x)


def _udl(s):
    w, rng = s.split("@")
    a, b = rng.split("-")
    return float(w), float(a), float(b)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="beamcalc", description="Beam load calculator")
    ap.add_argument("--length", type=float, required=True, help="span in m")
    ap.add_argument("--support", choices=["simply_supported", "cantilever"], default="simply_supported")
    ap.add_argument("--point", type=_point, action="append", default=[], metavar="P@x",
                    help="point load P kN at x m, e.g. 20@3 (repeatable)")
    ap.add_argument("--udl", type=_udl, action="append", default=[], metavar="w@a-b",
                    help="UDL w kN/m from a to b m, e.g. 5@0-6 (repeatable)")
    ap.add_argument("--material", choices=list(sections.MATERIALS), default="steel")
    ap.add_argument("--section", nargs="+", metavar="DIMS",
                    help="rect b h | circle d | i b h tf tw  (metres)")
    ap.add_argument("--plot", metavar="FILE", help="save diagrams to a PNG")
    a = ap.parse_args(argv)

    E, allow = sections.MATERIALS[a.material]
    sec = None
    if a.section:
        kind, *dims = a.section
        dims = [float(d) for d in dims]
        sec = {"rect": sections.rectangle, "circle": sections.circle, "i": sections.i_section}[kind](*dims)

    beam = Beam(a.length, a.support, E=E, I=sec["I"] if sec else 8.0e-5)
    for P, x in a.point:
        beam.add_point_load(P, x)
    for w, s, e in a.udl:
        beam.add_udl(w, s, e)

    s = beam.summary()
    print(f"\nBeam: {a.length} m, {a.support.replace('_', ' ')}, {a.material}")
    print("Reactions:", ", ".join(f"{k} = {v:.2f}" for k, v in s["reactions"].items()))
    print(f"Max shear       : {s['max_shear_kN']:.2f} kN")
    print(f"Max moment      : {s['max_moment_kNm']:.2f} kN·m at x = {s['max_moment_at_m']:.2f} m")
    print(f"Max deflection  : {s['max_deflection_mm']:.2f} mm at x = {s['max_deflection_at_m']:.2f} m "
          f"(L/{s['span_over_deflection']:.0f})")
    if sec:
        c = sections.check(s, sec, allow, a.length)
        ok = lambda b: "OK" if b else "FAILS"
        print(f"Bending stress  : {c['max_bending_stress_MPa']:.1f} MPa "
              f"(allow {c['allowable_stress_MPa']:.0f}) -> {ok(c['stress_ok'])}")
        print(f"Deflection check: limit L/360 = {c['deflection_limit_mm']:.1f} mm -> {ok(c['deflection_ok'])}")
    if a.plot:
        print("Diagrams saved to", plot_beam(beam, a.plot))


if __name__ == "__main__":
    main()
