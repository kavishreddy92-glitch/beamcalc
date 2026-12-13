"""Draw the loading, shear force, bending moment and deflection diagrams."""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_beam(beam, path: str = "beam.png", n: int = 2001) -> str:
    x = np.linspace(0, beam.length, n)
    V, M = beam.shear(x), beam.moment(x)
    xd, y = beam.deflection(n)

    fig, axes = plt.subplots(4, 1, figsize=(9, 10), sharex=True,
                             gridspec_kw={"height_ratios": [0.8, 1, 1, 1]})
    ax = axes[0]
    ax.plot([0, beam.length], [0, 0], color="#333", lw=6, solid_capstyle="butt")
    if beam.support == "simply_supported":
        ax.plot(0, -0.12, marker="^", ms=14, color="#555")
        ax.plot(beam.length, -0.12, marker="o", ms=10, color="#555")
    else:
        ax.axvline(0, color="#555", lw=8)
    for p in beam.point_loads:
        ax.annotate("", xy=(p.x, 0.05), xytext=(p.x, 0.8),
                    arrowprops=dict(arrowstyle="->", lw=2, color="#c0392b"))
        ax.text(p.x, 0.85, f"{p.P:g} kN", ha="center", va="bottom", fontsize=9)
    for u in beam.udls:
        ax.fill_between([u.start, u.end], 0.08, 0.45, color="#2e86c1", alpha=0.3)
        ax.text((u.start + u.end) / 2, 0.5, f"{u.w:g} kN/m", ha="center", fontsize=9)
    ax.set_ylim(-0.4, 1.3); ax.set_yticks([]); ax.set_title(f"Loading ({beam.support.replace('_', ' ')})")

    for ax, data, title, unit, color in [
        (axes[1], V, "Shear force", "kN", "#2e86c1"),
        (axes[2], M, "Bending moment", "kN·m", "#c0392b"),
        (axes[3], y * 1e3, "Deflection", "mm", "#27ae60"),
    ]:
        xs = xd if title == "Deflection" else x
        ax.plot(xs, data, color=color, lw=2)
        ax.fill_between(xs, data, 0, color=color, alpha=0.15)
        ax.axhline(0, color="#333", lw=0.8)
        i = np.argmax(np.abs(data))
        ax.annotate(f"{data[i]:.2f} {unit}", (xs[i], data[i]), textcoords="offset points",
                    xytext=(0, 8 if data[i] >= 0 else -14), ha="center", fontsize=9)
        ax.set_title(title); ax.set_ylabel(unit); ax.grid(alpha=0.3)
    axes[-1].set_xlabel("Position along beam, x (m)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path
