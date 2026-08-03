# periodic-slab

Mathematically exact, invertible reparameterisation of a periodic 3D unit cube
into a rectangular slab.

This utility maps a cube with periodic boundary conditions onto an
`a × b × (1/(a*b))` slab by changing the fundamental domain of the 3-torus.
The underlying transform is exact, O(1) per point, vectorisable, and invertible.
The Python implementation uses NumPy `float64`, so computed coordinates and
round trips are accurate to machine precision rather than symbolically exact.

## Visual overview

![A fixed periodic curve remapped while the unit cube changes into a 4 by 4 slab](assets/periodic-slab-transform.gif)

The animation follows one curve that is fixed in the periodic unit cube. Its
image may appear as several pieces when it crosses the boundary of the displayed
fundamental domain, but no part is copied or discarded. The regularly spaced
purple markers preserve point-to-point correspondence throughout the animation.

The domain first changes from `1 × 1 × 1` to `1 × 4 × 1/4`, then to
`4 × 4 × 1/16`. Its volume remains one because the depth is always `1/(a*b)`;
the small gauge on the right shows this shrinking dimension. The fixed cube
curve was chosen so that its final image is a circle in the `4 × 4` face.

The smooth frames between the three labelled endpoint geometries are visual
interpolations. The exact transform implemented by this package requires
positive integer values of `a` and `b`.

## Why this exists

This avoids common ad-hoc approaches such as padding, duplication, or
interpolation when working with periodic 3D data.

Typical use cases:

- simulation visualisation
- periodic volume diagnostics
- algorithm testing with periodic domains
- texture / field unwrapping

## Installation

Clone the repository and install its dependencies:

```bash
python -m pip install -r requirements.txt
```

## Forward transform

```python
from periodic_slab import cube_to_slab

X, Y, Z = cube_to_slab(x, y, z, a=4, b=2)
```

`x`, `y`, and `z` may be scalars or broadcast-compatible array-like values in
`[0, 1)`. The positive integer dimensions `a` and `b` produce coordinates in
the ranges `X ∈ [0, a)`, `Y ∈ [0, b)`, and `Z ∈ [0, 1/(a*b))`.

The slab is cut along planes satisfying
`z - x/a - y/b = constant (mod 1)`.

## Inverse transform

```python
from slab_to_cube import slab_to_cube

x, y, z = slab_to_cube(X, Y, Z, a=4, b=2)
```

The inverse accepts scalars or broadcast-compatible array-like slab
coordinates in the ranges above. A forward/inverse round trip recovers the
original periodic coordinates to `float64` machine precision.

## Demo

Run the visual comparison with:

```bash
python demo.py
```

The demo requires Matplotlib in addition to NumPy; both are listed in
`requirements.txt`.

## Numerical boundaries

The coordinate intervals are half-open. Values exactly on, or extremely close
to, a partition boundary can be assigned according to normal floating-point
rounding. Code comparing coordinates should therefore use an appropriate
numerical tolerance.
