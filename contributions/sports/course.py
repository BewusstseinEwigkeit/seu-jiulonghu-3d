"""Track dimensions in metres and a continuous, anti-clockwise running line."""

from math import pi, cos, sin, tau

HALF = 84.39 / 2
R = 36.50
LANE = 1.22
N = 8
# World Athletics, Marking Plan for the 400 m Standard Track, start A.
# Use the published marks, including their millimetre rounding.
STAGGER_400 = (0.0, 7.038, 14.704, 22.370, 30.034, 37.700, 45.366, 53.032)
OUT = R + N * LANE
FENCE_X, FENCE_Y = 50.7, 89.7
WEST_GATES = (-56.29, 55.01)
POST_OFFSET = 2.59
POST_WIDTH = 0.353


def measuring_radius(i):
    """i is zero-based. A raised kerb changes the offset for the first lane."""
    if not 0 <= i < N:
        raise ValueError(i)
    return R + i * LANE + (0.30 if not i else 0.20)


def lap(i):
    return 4 * HALF + tau * measuring_radius(i)


def point(i, s):
    """Return x, y, outward normal angle at distance s past the finish."""
    r = measuring_radius(i)
    s %= lap(i)
    bend = pi * r
    if s < bend:
        a = pi + s / r
        return r * cos(a), -HALF + r * sin(a), a
    s -= bend
    if s < 2 * HALF:
        return r, -HALF + s, 0.0
    s -= 2 * HALF
    if s < bend:
        a = s / r
        return r * cos(a), HALF + r * sin(a), a
    return -r, HALF - (s - bend), pi


def perimeter(margin, samples=160):
    """Outside edge of both bends and sprint run-offs as one continuous polygon."""
    from math import asin

    r = OUT + margin
    north, south = 71.0 + margin, -59.0 - margin
    top = pi - asin((north - HALF) / r)
    bottom = pi + asin((-south - HALF) / r)
    points = []
    for i in range(samples + 1):
        a = top * i / samples
        points.append((r * cos(a), HALF + r * sin(a)))
    points.extend([(-r, north), (-r, south)])
    for i in range(samples + 1):
        a = bottom + (tau - bottom) * i / samples
        points.append((r * cos(a), -HALF + r * sin(a)))
    return points
