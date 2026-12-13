# beamcalc: beam load calculator

A small Python tool that analyses a loaded beam. It works out:

- **Support reactions**, from static equilibrium (ΣF = 0, ΣM = 0)
- **Shear force and bending moment** at every point along the beam (method of sections)
- **Deflection**, by numerically integrating the Euler–Bernoulli beam equation **EI·y″ = M(x)**
- **Design checks**: bending stress σ = M/Z against an allowable stress, and deflection against span/360

It supports **simply supported** and **cantilever** beams with any mix of **point loads** and **uniformly distributed loads (UDLs)**. It has rectangle, circle and I-section cross-sections and steel, concrete, timber and aluminium properties.

![Example output](docs/example.png)

## Quick start

```bash
pip install -r requirements.txt
python -m beamcalc --length 6 --point 20@2 --udl 5@0-6 \
    --section rect 0.2 0.4 --material timber --plot docs/example.png
```

```
Beam: 6.0 m, simply supported, timber
Reactions: R_A = 28.33, R_B = 21.67
Max shear       : 28.33 kN
Max moment      : 46.66 kN·m at x = 2.00 m
Max deflection  : -13.76 mm at x = 2.87 m (L/436)
Bending stress  : 8.7 MPa (allow 8) -> FAILS
Deflection check: limit L/360 = 16.7 mm -> OK
```

Here the timber beam is stiff enough but over-stressed, so a deeper section is needed.

| Option | Meaning |
|---|---|
| `--length L` | span in metres |
| `--support` | `simply_supported` (default) or `cantilever` (fixed at x = 0) |
| `--point P@x` | point load of P kN at x m (repeatable) |
| `--udl w@a-b` | w kN/m from a to b m (repeatable) |
| `--section` | `rect b h`, `circle d` or `i b h tf tw` (metres) |
| `--material` | `steel`, `concrete`, `timber`, `aluminium` |
| `--plot FILE` | save the loading, shear, moment and deflection diagrams |

You can also use it as a library:

```python
from beamcalc import Beam
beam = Beam(6, "cantilever").add_point_load(10, 6).add_udl(2)
print(beam.summary())
```

## The maths

**Reactions (simply supported).** Taking moments about the left support A gives R_B = Σ(Pᵢ·xᵢ)/L. Vertical equilibrium then gives R_A = W − R_B.

**Internal forces.** If you cut the beam at x and look at everything to the left, V(x) is the upward force minus the load, and M(x) is the moment of those forces about the cut. A UDL counts as its resultant acting at the centroid of the loaded length.

**Deflection.** Curvature κ = M/EI. Integrating once gives slope and integrating again gives deflection. The code uses the cumulative trapezium rule, then applies boundary conditions to fix the two integration constants:
- simply supported: y(0) = y(L) = 0
- cantilever: y(0) = 0 and y′(0) = 0

**Second moment of area.** For a rectangle, I = bh³/12. Doubling the depth makes the beam 8× stiffer, which is why beams are deep rather than wide.

## Validation

`tests/test_beam.py` compares the numerical results with standard closed-form solutions:

| Case | Formula |
|---|---|
| Simply supported, central point load | M = PL/4, δ = PL³/48EI |
| Simply supported, full UDL | M = wL²/8, δ = 5wL⁴/384EI |
| Cantilever, end point load | δ = PL³/3EI |
| Cantilever, full UDL | δ = wL⁴/8EI |

```bash
python -m pytest
```

All results agree to within 0.1%.

## Limitations

This is a learning tool, not design software. It assumes linear-elastic, small-deflection behaviour and statically determinate beams only. The material allowable stresses are indicative values, not code values (e.g. IS 800 / IS 456 / Eurocode). It does not cover shear or buckling checks, load factors or continuous beams. Those would be good next steps.
