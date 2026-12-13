"""Core beam analysis: reactions, shear force, bending moment and deflection.

Sign conventions
----------------
* x runs from the left end of the beam (x = 0) to the right end (x = L), in metres.
* Loads acting downward are positive (kN, kN/m).
* Shear V(x): sum of upward forces to the LEFT of the section.
* Moment M(x): sagging (beam curves like a smile) is positive.
* Deflection y(x): upward is positive, so a sagging beam has negative y.
"""

from dataclasses import dataclass, field
import numpy as np


@dataclass
class PointLoad:
    P: float  # kN, downward positive
    x: float  # m from left end


@dataclass
class UDL:
    """Uniformly distributed load of w kN/m between x = start and x = end."""
    w: float
    start: float
    end: float

    @property
    def total(self) -> float:
        return self.w * (self.end - self.start)

    @property
    def centroid(self) -> float:
        return (self.start + self.end) / 2


SUPPORTS = ("simply_supported", "cantilever")


@dataclass
class Beam:
    length: float                       # m
    support: str = "simply_supported"   # or "cantilever" (fixed at x = 0, free at x = L)
    E: float = 200e9                    # Young's modulus, Pa (default: structural steel)
    I: float = 8.0e-5                   # second moment of area, m^4
    point_loads: list = field(default_factory=list)
    udls: list = field(default_factory=list)

    def __post_init__(self):
        if self.support not in SUPPORTS:
            raise ValueError(f"support must be one of {SUPPORTS}")
        if self.length <= 0:
            raise ValueError("length must be positive")

    # ---------- adding loads ----------
    def add_point_load(self, P: float, x: float) -> "Beam":
        if not 0 <= x <= self.length:
            raise ValueError(f"point load at x={x} is off the beam")
        self.point_loads.append(PointLoad(P, x))
        return self

    def add_udl(self, w: float, start: float = 0.0, end: float | None = None) -> "Beam":
        end = self.length if end is None else end
        if not 0 <= start < end <= self.length:
            raise ValueError(f"UDL from {start} to {end} is not on the beam")
        self.udls.append(UDL(w, start, end))
        return self

    # ---------- statics ----------
    def _total_load_and_moment_about_left(self):
        W = sum(p.P for p in self.point_loads) + sum(u.total for u in self.udls)
        M0 = sum(p.P * p.x for p in self.point_loads) + sum(u.total * u.centroid for u in self.udls)
        return W, M0

    def reactions(self) -> dict:
        """Support reactions from equilibrium (sum Fy = 0, sum M = 0). kN and kN·m."""
        W, M_about_A = self._total_load_and_moment_about_left()
        if self.support == "simply_supported":
            R_B = M_about_A / self.length      # moments about the left support A
            R_A = W - R_B                      # vertical equilibrium
            return {"R_A": R_A, "R_B": R_B}
        # cantilever fixed at x = 0
        return {"R_A": W, "M_A": -M_about_A}   # hogging fixing moment is negative

    # ---------- internal forces (method of sections, exact) ----------
    def _load_left_of(self, x):
        """Total load and its moment about the section, for everything left of x."""
        x = np.asarray(x, dtype=float)
        F = np.zeros_like(x)
        Mx = np.zeros_like(x)
        for p in self.point_loads:
            left = x > p.x
            F += np.where(left, p.P, 0.0)
            Mx += np.where(left, p.P * (x - p.x), 0.0)
        for u in self.udls:
            covered = np.clip(x, u.start, u.end) - u.start      # loaded length left of x
            F += u.w * covered
            Mx += u.w * covered * (x - (u.start + covered / 2))
        return F, Mx

    def shear(self, x):
        r = self.reactions()
        F, _ = self._load_left_of(x)
        V = r["R_A"] - F
        if self.support == "simply_supported":
            V = np.where(np.asarray(x) >= self.length, V + r["R_B"], V)
        return V

    def moment(self, x):
        r = self.reactions()
        x = np.asarray(x, dtype=float)
        _, Mx = self._load_left_of(x)
        M = r["R_A"] * x - Mx
        if self.support == "cantilever":
            M = M + r["M_A"]
        return M

    # ---------- deflection: integrate EI y'' = M twice ----------
    def deflection(self, n: int = 2001):
        """Return (x, y) with y in metres, by numerically integrating the
        Euler–Bernoulli equation EI·y'' = M(x) and applying boundary conditions."""
        x = np.linspace(0, self.length, n)
        kappa = self.moment(x) * 1e3 / (self.E * self.I)   # kN·m -> N·m, curvature 1/m
        slope = _cumtrapz(kappa, x)                         # y'  = ∫κ dx + C1
        y = _cumtrapz(slope, x)                             # y   = ∫∫κ + C1·x + C2
        if self.support == "simply_supported":
            # y(0) = 0 and y(L) = 0  ->  C2 = 0, C1 = -y(L)/L
            y = y - y[-1] * x / self.length
        # cantilever: y(0) = 0, y'(0) = 0 are already satisfied by starting integration at 0
        return x, y

    # ---------- summary ----------
    def summary(self, n: int = 2001) -> dict:
        x = np.linspace(0, self.length, n)
        V, M = self.shear(x), self.moment(x)
        xd, y = self.deflection(n)
        iM, iy = np.argmax(np.abs(M)), np.argmax(np.abs(y))
        return {
            "reactions": self.reactions(),
            "max_shear_kN": float(np.max(np.abs(V))),
            "max_moment_kNm": float(M[iM]),
            "max_moment_at_m": float(x[iM]),
            "max_deflection_mm": float(y[iy] * 1e3),
            "max_deflection_at_m": float(xd[iy]),
            "span_over_deflection": float(self.length / abs(y[iy])) if y[iy] else float("inf"),
        }


def _cumtrapz(f, x):
    out = np.zeros_like(f)
    out[1:] = np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(x))
    return out
