"""Meiyuan. A local, north–south oval shared by the field and running events."""

from math import sin, cos, pi, acos, sqrt
from mathutils import Vector
from geometry import Geo, TAU, Y, Z, axes, polar, steps
from course import HALF, R, LANE, N, OUT, STAGGER_400, measuring_radius, point, lap, perimeter
from course import FENCE_X, FENCE_Y, WEST_GATES, POST_WIDTH, POST_OFFSET
from project import PITCH, TRACK

RUN = "场 01 · 塑胶面层与排水"
MARK = "场 02 · 八道分道线与起终点"
SOCCER = "场 03 · 足球场与球门"
BARRIER = "场 04 · 可选围网"
NARC = 160
CURVE = [(i, a) for i in (1, -1) for a in steps(0 if i > 0 else pi, pi if i > 0 else TAU, NARC)]


def arc(i, a, d, z):
    return polar(a, d, z) + Y * (i * HALF)


def ribbon(g, mat, lo, hi, z):
    pairs = [(arc(i, a, lo, z), arc(i, a, hi, z)) for i, a in CURVE]
    g.strip(mat, pairs + [pairs[0]])


def subgrade(site):
    g = Geo()
    outline = perimeter(0.41)
    top = perimeter(0.191)
    g.prism("base", outline, -0.156, -0.016)
    g.prism("track", top, -0.017, 0)
    # The perimeter follows the sprint straight, so no curb crosses any lane.
    g.strip("clad", [[(x, y, 0.002) for x, y in row] for row in (outline, top)], closed=True)
    ribbon(g, "base", R - 0.32, R - 0.022, 0.006)
    ribbon(g, "chalk", R - 0.051, R, 0.055)
    for d in (R - 0.051, R):
        g.strip("chalk", [[arc(i, a, d, h) for i, a in CURVE] for h in (0, 0.055)], closed=True, flip=d < R)
    # Channel grates return around the kerb, with a dark recessed slot.
    for i in (-1, 1):
        for y in steps(-HALF + 0.111, HALF - 0.111, 421):
            g.box("gun", i * (R - 0.182), y, 0.008, 0.182, 0.039, 0.007)
        for j in range(572):
            a = (j + 0.5) * pi / 572 + (pi if i < 0 else 0)
            g.box("gun", *arc(i, a, R - 0.182, 0.008), 0.182, 0.039, 0.007, a)

    # Grass perimeter clipped to the inner oval. Red run-offs beyond the goal lines.
    def boundary(y):
        return sqrt((R - 0.319) ** 2 - max(0, abs(y) - HALF) ** 2)

    ys = steps(-55.25, 55.25, 18)
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        rows = []
        for y in steps(y0, y1, 16 if max(abs(y0), abs(y1)) > HALF else 1):
            dx = boundary(y)
            rows.append(((-dx, y, 0.016), (dx, y, 0.016)))
        g.strip("pitch2" if j % 2 else "pitch", rows)
    for i in (-1, 1):
        y = i * 55.25
        g.box("pitch", 0, y, 0.006, 2 * boundary(y), 0.024, 0.02)
    site.part(RUN, "400 m 环道 · 内沿与草皮", g)


# Stroke paths in a compact half-metre wide lane stencil. +Y is race direction.
DIGITS = (
    ((-0.53, 0.58), (0, 1), (0, -1)),
    (
        (-0.84, 0.62),
        (-0.64, 0.93),
        (0.44, 0.93),
        (0.8, 0.77),
        (0.8, 0.25),
        (-0.8, -0.72),
        (-0.8, -0.94),
        (0.88, -0.94),
    ),
    (
        (-0.82, 0.88),
        (0.79, 0.88),
        (0.79, 0.6),
        (-0.18, 0.04),
        (0.5, 0.04),
        (0.81, -0.22),
        (0.81, -0.64),
        (0.5, -0.92),
        (-0.65, -0.92),
        (-0.85, -0.73),
    ),
    ((0.43, -1), (0.43, 1), (-0.86, -0.28), (0.98, -0.28)),
    (
        (0.81, 0.92),
        (-0.71, 0.92),
        (-0.71, 0.12),
        (0.52, 0.12),
        (0.81, -0.1),
        (0.81, -0.62),
        (0.49, -0.9),
        (-0.48, -0.9),
        (-0.81, -0.71),
    ),
    (
        (0.66, 0.86),
        (-0.22, 0.86),
        (-0.78, 0.3),
        (-0.78, -0.63),
        (-0.51, -0.91),
        (0.49, -0.91),
        (0.78, -0.65),
        (0.78, -0.17),
        (0.51, 0.07),
        (-0.78, 0.07),
    ),
    ((-0.84, 0.69), (-0.84, 0.93), (0.78, 0.93), (0.78, 0.67), (-0.29, -0.96)),
    (
        (-0.43, 0.0),
        (-0.79, 0.21),
        (-0.79, 0.69),
        (-0.43, 0.91),
        (0.43, 0.91),
        (0.79, 0.69),
        (0.79, 0.21),
        (0.43, 0),
        (-0.43, 0),
        (-0.81, -0.22),
        (-0.81, -0.69),
        (-0.43, -0.91),
        (0.43, -0.91),
        (0.81, -0.69),
        (0.81, -0.22),
        (0.43, 0.0),
    ),
)


def lane_id(g, i, at, yaw):
    u, v = axes(yaw)
    pts = [at + u * (x * 0.29) + v * (y * 0.612) for x, y in DIGITS[i]]
    for p, q in zip(pts, pts[1:]):
        g.beam("chalk", p, q, 0.093, 0.0004)
    for p in pts:
        g.rod("chalk", p - Z * 0.00026, p + Z * 0.00026, 0.0465, 10)


def markings(site):
    g = Geo()
    for j in range(N + 1):
        d = R + j * LANE
        ribbon(g, "chalk", d - 0.05, d, 0.00065)
        for lo, hi in ((-59.0, -HALF), (HALF, 71.0)):
            g.box("chalk", -d + 0.025, (lo + hi) / 2, 0.00043, 0.05, hi - lo, 0.00027)
    for s in (0, 100, 110):
        g.box("chalk", -(R + OUT) / 2, -HALF + s, 0.001, N * LANE, 0.05, 0.0004)
    # Measure each event along the running line; markings use lane coordinates.
    for i in range(N):
        d = R + i * LANE
        mid = d + LANE / 2
        advance = STAGGER_400[i]

        def stroke(s, lateral, length, colour, h=0.001, *, i=i, d=d):
            x, y, a = point(i, s)
            pos = Vector((x, y, h)) + polar(a, d + lateral - measuring_radius(i), 0)
            g.box(colour, *pos, length, 0.05, 0.00038, a)
            return pos, a

        lane_id(g, i, Vector((-mid, -HALF + 1.27, 0.001)), pi)
        for dist in (100, 110):
            lane_id(g, i, Vector((-mid, -HALF + dist + 1.27, 0.001)), pi)
        if i > 0:
            stroke(advance, LANE / 2, LANE, "chalk")
            a = pi + (advance - 1.16) / measuring_radius(i)
            lane_id(g, i, arc(-1, a, mid, 0.001), a)
        stroke((lap(i) + advance) / 2, LANE / 2, LANE, "chalk")
        # 4×100 m: 30 m zones; the scratch line is 20 m into each one.
        for s in (100, 200, 300):
            for delta, direction in ((-20, 1), (10, -1)):
                p, a = stroke(advance + s + delta, 0.55, 1.1, "foul", 0.00135)
                u, v = axes(a)
                tip = p + 0.55 * u
                g.beam("foul", tip, tip + 0.106 * (direction * v - u), 0.05, 0.00042)
            if s != 200:
                stroke(advance + s, LANE / 2, 0.4, "chalk")
        # Ten 400 m hurdle stations, 45 m to the first and 35 m apart.
        for s in range(45, 361, 35):
            for loc in (0.05, LANE - 0.1):
                stroke(advance + s, loc, 0.1, "fence", 0.00142)
    ob = site.part(MARK, "八道 50 mm 分道线 · 终点与前伸数", g)
    ob.visible_shadow = False


def football(site):
    lines, goal = Geo(), Geo()
    z = 0.0185

    def stripe(x, y, w, d):
        lines.box("chalk", x, y, z, w, d, 0.004)

    def spot(x, y, r):
        lines.rod("chalk", (x, y, z - 0.002), (x, y, z + 0.0024), r, 24)

    # IFAB measurements run to the outside edges of the white lines.
    stripe(0, 0, 67.8, 0.10)
    spot(0, 0, 0.151)
    lines.annulus("chalk", 0, 0, 0.0208, 9.05, 9.15, 128)
    for i in (-1, 1):
        stripe(i * 33.95, 0, 0.1, 105)
        stripe(0, i * 52.45, 67.8, 0.1)
        spot(0, i * 41.5, 0.126)
        a = acos(5.50 / 9.15)
        base = -pi / 2 * i
        lines.annulus("chalk", 0, i * 41.5, 0.0208, 9.05, 9.15, 56, base - a, base + a)
        for dx, dy in ((20.16, 16.5), (9.16, 5.50)):
            stripe(0, i * (52.55 - dy), 2 * dx, 0.1)
            for s in (-1, 1):
                stripe(s * (dx - 0.05), i * (52.5 - dy / 2), 0.1, dy - 0.2)
        for s in (-1, 1):
            x, y = s * 34, i * 52.5
            t = {(1, 1): pi, (-1, 1): 1.5 * pi, (-1, -1): 0, (1, -1): pi / 2}[s, i]
            lines.annulus("chalk", x, y, 0.0207, 0.9, 1.0, 24, t, t + pi / 2)
            lines.rod("chalk", (x, y, 0.012), (x, y, 1.592), 0.015, 8)
            lines.add(
                "foul",
                [
                    (x, y, 1.56),
                    (x, y, 1.282),
                    (x + 0.119, y + 0.12, 1.26),
                    (x + 0.356, y + 0.132, 1.29),
                    (x + 0.101, y + 0.127, 1.525),
                ],
                [(0, 1, 2, 4), (4, 2, 3)],
            )
    site.part(SOCCER, "足球 · 105 m × 68 m 与角旗", lines)
    # 7.32 × 2.44 m clear opening; double return with net sag.
    y0, post = 52.45, 3.71
    for s in (-1, 1):
        x = s * post
        goal.rod("chalk", (x, y0, 0.014), (x, y0, 2.508), 0.05, 16)
        goal.rod("chalk", (x, y0, 0.052), (x, y0 + 1.957, 0.052), 0.033, 12)
        goal.rod("chalk", (x, y0, 2.485), (x, y0 + 0.839, 2.44), 0.029, 12)
        goal.rod("sill", (x, y0 + 0.839, 2.44), (x, y0 + 1.957, 0.052), 0.022, 12)
        goal.rod("sill", (x, y0, 1.83), (x, y0 + 0.77, 2.439), 0.025)
    goal.rod("chalk", (-post, y0, 2.506), (post, y0, 2.506), 0.05, 16)
    goal.rod("chalk", (-post, y0 + 1.957, 0.052), (post, y0 + 1.957, 0.052), 0.033, 12)

    def at(x, t):
        bow = max(0, 1 - (x / post) ** 2)
        return Vector(
            (x, y0 + 0.839 + 1.118 * t + bow * 0.127 * sin(pi * t), 2.44 - 2.388 * t - 0.133 * bow * (1 - t))
        )

    for x in steps(-post, post, 62):
        goal.rod("chalk", (x, y0, 2.51), at(x, 0), 0.0036, 5)
        path = [at(x, t) for t in steps(0, 1, 7)]
        for p, q in zip(path, path[1:]):
            goal.rod("chalk", p, q, 0.0036, 5)
    for t in steps(0, 1, 21):
        pts = [at(x, t) for x in steps(-post, post, 10)]
        for p, q in zip(pts, pts[1:]):
            goal.rod("chalk", p, q, 0.0036, 5)
        for x in (-post, post):
            goal.rod("chalk", (x, y0, at(x, t).z), at(x, t), 0.0036, 5)
    for t in steps(0, 1, 7)[1:-1]:
        pts = [Vector((x, y0, 2.51)).lerp(at(x, 0), t) for x in steps(-post, post, 10)]
        for p, q in zip(pts, pts[1:]):
            goal.rod("chalk", p, q, 0.0036, 5)
    for x in (-post, post):
        for d in steps(0.12, 1.88, 16):
            h = 2.44 if d <= 0.839 else 2.44 - (d - 0.839) / 1.118 * 2.388
            goal.rod("chalk", (x, y0 + d, 0.052), (x, y0 + d, h), 0.0036, 5)
    ob = site.part(SOCCER, "北球门 · 网绳", goal)
    site.place(SOCCER, "南球门 · 网绳", ob.data, yaw=pi)


def fences(site):
    """Standard panel instanced round the perimeter, with open west approaches."""
    panel, base, bench = Geo(), Geo(), Geo()
    # The two families of diagonal wires sit on different faces of the frame.
    w, h = 3.0, 1.756
    for z in (0.39, 2.204):
        panel.box("fence", 0, 0, z, w, 0.046, 0.056)
    panel.box("fence", -w / 2, 0, 1.328, 0.083, 0.083, 1.937)
    panel.box("fence", -w / 2, 0, 2.298, 0.103, 0.104, 0.052)
    for sign in (-1, 1):
        for i in range(-17, 30):
            k = i * 0.0997
            u, v = max(0, -k), min(h, w - k)
            if v - u < 0.001:
                continue
            a = (sign * (k + u - w / 2), sign * 0.0031, 0.418 + u)
            b = (sign * (k + v - w / 2), sign * 0.0031, 0.418 + v)
            panel.rod("fence", a, b, 0.0034, 4, smooth=False)
    mesh = panel.mesh(site, "绿网 · 菱形钢丝 3 m 标准节")

    def panels(x, y, length, yaw, n):
        u = axes(yaw)[0]
        a = Vector((x, y, 0))
        b = a + length * u
        base.beam("wall", a + 0.127 * Z, b + 0.127 * Z, 0.32, 0.483)
        base.beam("coping", a + 0.364 * Z, b + 0.364 * Z, 0.373, 0.064)
        base.box("fence", b.x, b.y, 1.326, 0.094, 0.094, 1.95)
        for j in range(n):
            ob = site.place(BARRIER, "围网", mesh, a.lerp(b, (j + 0.5) / n), yaw)
            ob.scale.x = length / w / n

    low, high = WEST_GATES
    for s, y in ((-1, low), (1, high)):
        panels(-FENCE_X, s * FENCE_Y, 2 * FENCE_X, 0, 34)
        t = y + s * POST_OFFSET
        panels(-FENCE_X, t, FENCE_Y - abs(t), s * pi / 2, 11)
    panels(FENCE_X, -FENCE_Y, 2 * FENCE_Y, pi / 2, 60)
    panels(-FENCE_X, low + POST_OFFSET, high - low - 2 * POST_OFFSET, pi / 2, 36)
    # Flush green apron under the west shelters. Portal axes meet paths
    # 300020028 and 300020044 within their opening widths.
    base.box("pitch", 0, 0, -0.074, 101.4, 179.4, 0.132)
    for s in (-1, 1):
        base.box("pitch", s * 48.67, 0, -0.023, 4.039, 179.21, 0.038)
        for y in WEST_GATES:
            base.box("clad", -FENCE_X, y + POST_OFFSET * s, 1.081, POST_WIDTH, POST_WIDTH, 2.436)
    site.part(BARRIER, "场边绿带与西侧出入口", base)

    # Curved, translucent twin-wall cover on the same side as the entry paths.
    path = [(-0.626, 0.248), (-0.626, 1.178)]
    path += [(0.408 + 1.034 * cos(t), 1.178 + 1.034 * sin(t)) for t in steps(pi, pi / 2, 14)[1:]]
    path.append((0.887, 2.212))
    bench.strip("clear", [[(x, y, z) for x, z in path] for y in (-2.833, 2.833)], smooth=True)
    for y in steps(-2.833, 2.833, 4):
        for (x, z), (a, b) in zip(path, path[1:]):
            bench.beam("chalk", (x, y, z), (a, y, b), 0.055, 0.041)
        bench.box("sill", -0.624, y, 0.126, 0.098, 0.098, 0.268)
        bench.box("al", -0.086, y, 0.237, 0.132, 0.064, 0.474)
        bench.box("al", -0.086, y, 0.023, 0.62, 0.191, 0.051)
    for x, z in ((-0.627, 0.289), (-0.627, 1.171), (0.884, 2.212), (0.08, 0.449)):
        bench.box("chalk", x, 0, z, 0.076, 5.72, 0.069)
    # Ribbed moulded buckets with rolled front lip, two fittings and backrest.
    shell = [
        (0.311, 0.484),
        (0.302, 0.537),
        (0.277, 0.552),
        (0.197, 0.559),
        (-0.054, 0.524),
        (-0.103, 0.541),
        (-0.141, 0.621),
        (-0.195, 0.955),
        (-0.221, 0.983),
        (-0.255, 0.977),
        (-0.266, 0.951),
        (-0.192, 0.544),
        (-0.141, 0.495),
        (0.217, 0.506),
        (0.273, 0.487),
    ]
    for j in range(10):
        y = (j - 4.5) * 0.541
        rows = []
        for t in (-1, -0.91, -0.67, 0, 0.67, 0.91, 1):
            row = []
            for x, h in shell:
                edge = max(0, abs(t) - 0.77) / 0.23
                row.append(
                    (
                        x + (0.061 * t * t if h > 0.6 else -0.05 * edge if x > 0.2 else 0),
                        y + 0.246 * t,
                        h + (0.037 * t * t if h < 0.6 else -0.07 * edge),
                    )
                )
            rows.append(row)
        start = len(bench.coords)
        n = len(shell)
        bench.strip("cyan", rows, closed=True, smooth=True)
        bench.face("cyan", range(start + n - 1, start - 1, -1))
        bench.face("cyan", range(start + 6 * n, start + 7 * n))
        for s in (-1, 1):
            k = y + s * 0.127
            bench.box("gun", 0.06, k, 0.489, 0.322, 0.037, 0.062)
            bench.rod("sill", (-0.163, k, 0.653), (-0.095, k, 0.653), 0.015, 8)
    # Water drip and two rail returns.
    for m, x, z, w, h in (
        ("al", 0.902, 2.187, 0.063, 0.109),
        ("al", -0.654, 0.493, 0.057, 0.22),
        ("sill", -0.681, 1.184, 0.074, 0.084),
    ):
        bench.box(m, x, 0, z, w, 5.795, h)
    unit = bench.mesh(site, "场边 · 10 座遮雨棚")
    for y in (-11.61, 11.61):
        site.place(BARRIER, "蓝席弧棚", unit, (-49.54, y, -0.003))


def build(site):
    site.anchor["ways"] = [TRACK, PITCH]
    site.anchor["lap_m"] = lap(0)
    site.anchor["lanes"] = N
    site.anchor["football_m"] = [105, 68]
    subgrade(site)
    markings(site)
    football(site)
    fences(site)
