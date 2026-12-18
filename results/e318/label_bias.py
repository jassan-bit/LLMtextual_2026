import math


def contrast(b_minus_a, a_minus_b):
    """First B means presence, then A means presence. Both margins point to presence."""
    if not all(map(math.isfinite, [b_minus_a, a_minus_b])):
        raise ValueError()
    return ((b_minus_a + a_minus_b) / 2, abs(b_minus_a - a_minus_b))
