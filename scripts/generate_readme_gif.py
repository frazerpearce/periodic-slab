"""Generate the continuously morphed slab animation embedded in the README."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "periodic-slab-transform.gif"
MARKER_COUNT = 32
CURVE_COLOR = "#7c3aed"
EDGE_COLOR = "#64748b"
GRID_COLOR = "#cbd5e1"


def smoothstep(value):
    """Ease a normalized transition without changing its endpoints."""
    return value * value * (3.0 - 2.0 * value)


def slab_to_cube(X, Y, Z, a, b):
    x = X % 1.0
    y = Y % 1.0
    n = np.floor(X).astype(int) + a * np.floor(Y).astype(int)
    r = Z + n / (a * b)
    z = (r + x / a + y / b) % 1.0
    return x, y, z


def cube_to_slab(x, y, z, a, b):
    r = (z - x / a - y / b) % 1.0
    n = np.floor(a * b * r).astype(int)
    return x + n % a, y + n // a, r - n / (a * b)


def fixed_cube_curve(count=721):
    """One cube curve chosen to become a circle in the 4x4 slab."""
    t = np.linspace(0.0, 2.0 * np.pi, count)
    X = 2.0 + 1.52 * np.cos(t)
    Y = 2.0 + 1.52 * np.sin(t)
    Z = (0.5 + 0.18 * np.sin(3.0 * t)) / 16.0
    return slab_to_cube(X, Y, Z, 4, 4)


def displayed_curve(a, b):
    """Interpolate the fixed curve's exact 1x1, 1x4, and 4x4 images."""
    x, y, z = fixed_cube_curve()
    q11 = cube_to_slab(x, y, z, 1, 1)
    q14 = cube_to_slab(x, y, z, 1, 4)
    q44 = cube_to_slab(x, y, z, 4, 4)
    if a == 1.0:
        fraction = (b - 1.0) / 3.0
        start, end = q11, q14
    else:
        fraction = (a - 1.0) / 3.0
        start, end = q14, q44
    return tuple((1.0 - fraction) * first + fraction * last
                 for first, last in zip(start, end))


def morph_frames():
    """Hold, stretch b continuously, stretch a continuously, then hold."""
    frames = []
    frames.extend((1.0, 1.0, 0) for _ in range(12))

    transition_count = 28
    for index in range(transition_count):
        fraction = smoothstep(index / (transition_count - 1))
        frames.append((1.0, 1.0 + 3.0 * fraction, index))

    for index in range(1, transition_count):
        fraction = smoothstep(index / (transition_count - 1))
        frames.append((1.0 + 3.0 * fraction, 4.0, transition_count + index))

    final_marker = (2 * transition_count - 1) % MARKER_COUNT
    frames.extend((4.0, 4.0, final_marker) for _ in range(12))
    return frames


def draw_grid(ax, a, b):
    """Draw integer reference lines only when they lie inside the current face."""
    for value in range(1, 4):
        if value < a:
            ax.plot([value, value], [0, b], color=GRID_COLOR, linewidth=0.8, zorder=1)
        if value < b:
            ax.plot([0, a], [value, value], color=GRID_COLOR, linewidth=0.8, zorder=1)


def split_curve(X, Y):
    jumps = (np.abs(np.diff(X)) > 0.5) | (np.abs(np.diff(Y)) > 0.5)
    return np.split(np.arange(len(X)), np.flatnonzero(jumps) + 1)


def draw_frame(ax, a, b, _selected):
    ax.clear()
    depth = 1.0 / (a * b)
    X, Y, _ = displayed_curve(a, b)
    marker_indices = np.linspace(0, len(X) - 1, MARKER_COUNT, endpoint=False).astype(int)

    ax.add_patch(
        Rectangle((0, 0), a, b, facecolor="#f8fafc", edgecolor=EDGE_COLOR,
                  linewidth=1.4, zorder=0)
    )
    draw_grid(ax, a, b)
    for segment in split_curve(X, Y):
        if len(segment) > 1:
            ax.plot(X[segment], Y[segment], color=CURVE_COLOR,
                    linewidth=2.8, zorder=2)
    ax.scatter(
        X[marker_indices], Y[marker_indices], s=20, color=CURVE_COLOR,
        edgecolor="white", linewidth=0.6, zorder=3,
    )
    # A side-on gauge makes the continuously shrinking third dimension visible.
    gauge_x = 4.55
    gauge_width = 0.58
    gauge_height = depth
    ax.add_patch(
        Rectangle((gauge_x, 0), gauge_width, gauge_height,
                  facecolor="#e2e8f0", edgecolor=EDGE_COLOR, linewidth=1.2)
    )
    ax.text(gauge_x + gauge_width / 2, -0.22, "thickness", ha="center",
            va="top", fontsize=9, color=EDGE_COLOR)
    ax.text(gauge_x + gauge_width / 2, gauge_height + 0.10, f"{depth:.3f}",
            ha="center", va="bottom", fontsize=9, color=EDGE_COLOR)

    ax.set_title(
        f"Continuous volume-preserving morph   {a:.2f} × {b:.2f} × {depth:.3f}",
        fontsize=12, weight="bold", pad=12,
    )
    ax.text(
        0.5, -0.08,
        f"volume = {a*b*depth:.1f}   •   fixed underlying cube curve",
        transform=ax.transAxes, ha="center", color=CURVE_COLOR,
        fontsize=10, weight="bold",
    )

    ax.set_xlim(-0.3, 5.45)
    ax.set_ylim(-0.35, 4.35)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames = morph_frames()

    fig, ax = plt.subplots(figsize=(8.4, 6.6), dpi=100)
    fig.patch.set_facecolor("white")
    fig.subplots_adjust(left=0.04, right=0.98, top=0.90, bottom=0.12)

    animation = FuncAnimation(
        fig,
        lambda frame: draw_frame(ax, *frame),
        frames=frames,
        interval=100,
        repeat=True,
    )
    animation.save(OUTPUT, writer=PillowWriter(fps=10), dpi=100)
    plt.close(fig)
    print(OUTPUT)


if __name__ == "__main__":
    main()
