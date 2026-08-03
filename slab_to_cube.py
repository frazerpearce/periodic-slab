from numbers import Integral

import numpy as np


def slab_to_cube(X, Y, Z, a, b):
    """
    Map a×b slab coordinates back to periodic unit-cube coordinates.

    Input:
      X in [0,a), Y in [0,b), Z in [0,1/(a*b))

    Output:
      x, y, z in [0,1), up to floating-point round-off
    """
    X = np.asarray(X, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    Z = np.asarray(Z, dtype=np.float64)

    if (
        not isinstance(a, Integral)
        or isinstance(a, (bool, np.bool_))
        or not isinstance(b, Integral)
        or isinstance(b, (bool, np.bool_))
        or a <= 0
        or b <= 0
    ):
        raise ValueError("a and b must be positive integers")

    a = int(a)
    b = int(b)
    ab = a * b

    x = X % 1.0
    y = Y % 1.0

    ia = np.floor(X).astype(np.int64)
    ib = np.floor(Y).astype(np.int64)
    n = ia + a * ib
    r = Z + n / ab

    z = (r + x / a + y / b) % 1.0

    return x, y, z
