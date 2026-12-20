"""Perimeter podium, fan stairs, teaching halls, exterior forecourts and lamps."""

from math import cos, pi, ceil, tan
from mathutils import Vector
from geometry import Geo, Z, X, Y, TAU, axes, polar, steps, xy
from arena import DECK, BAY, radius, bottom, PODIUM

STAIRS = "馆 05 · 东西主阶与栏杆"
WINGS = "馆 06 · 四座训练馆"
FORECOURT = "广场 · 铺装与灯列"


def railing(g, p, q, h=1.04, foot=False, spacing=1.57):
    a, b = Vector(p), Vector(q)
    n = max(1, ceil((b - a).length / spacing))
    for k in range(n + 1):
        loc = a.lerp(b, k / n)
        g.rod("inox", loc - Z * (0.033 if foot else 0.115), loc + Z * h, 0.032, 8)
        if foot:
            g.rod("base", loc - Z * 0.013, loc + Z * 0.05, 0.08, 10)
    for z, r in ((h, 0.043), (h * 0.68, 0.023), (h * 0.37, 0.023)):
        g.rod("al", a + z * Z, b + z * Z, r, 10)


def great_stairs(site):
    stones, bars, detail = Geo(), Geo(), Geo()
    outer, tread, rise, landing = 77.52, 0.416, DECK / 34, 2.08

    def wide(x):
        return 20.94 + (x - outer) * 0.161

    def loc(x, v, z):
        return Vector((x, wide(x) * v, z))

    def slab(g, m, x, y, v, w, lo, hi):
        g.prism(m, [loc(a, b, 0)[:2] for a, b in ((x, v), (x, w), (y, w), (y, v))], lo, hi)

    for half in (0, 1):
        x0 = outer - half * (17 * tread + landing)
        x1 = x0 - 17 * tread
        z = half * 17 * rise
        if half:
            slab(stones, "tread", x0, x0 + landing, -1, 1, -0.08, z)
            for j in (-1, 1):
                for v in (0.19, 0.394, 0.522, 0.718, 1):
                    railing(bars, loc(x0 + landing, j * v, z), loc(x0, j * v, z))
        for step in range(17):
            x = x0 - step * tread
            top = z + rise * (step + 1)
            for left, right in ((-1, -0.522), (-0.394, 0.394), (0.522, 1)):
                slab(stones, "tread", x, x - tread, left, right, -0.09, top)
                slab(detail, "coping", x + 0.021, x - 0.043, left, right, top - 0.037, top + 0.004)
                for v in steps(left, right, round((right - left) * wide(x) / 1.22))[1:-1]:
                    detail.beam("base", loc(x, v, top + 0.001), loc(x - tread, v, top + 0.001), 0.011, 0.004)
            for j in (-1, 1):
                if step in (0, 16):
                    slab(stones, "base", x, x - tread, 0.394 * j, 0.522 * j, -0.086, top + 0.187)
        for j in (-1, 1):
            for v in (0.19, 0.394, 0.522, 0.718, 1):
                p, q = loc(x0, v * j, z + 0.096), loc(x1, v * j, z + 17 * rise + 0.084)
                railing(bars, p, q)
                if v in (0.394, 0.522, 1):
                    stones.beam("coping", p, q, 0.213, 0.255)
                    stones.beam("base", p - 0.169 * Z, q - 0.169 * Z, 0.176, 0.122)
            # The narrow planted wells descend alongside each of the two flights.
            p, q = loc(x0, 0.458 * j, z + 0.012), loc(x1, 0.458 * j, z + 17 * rise - 0.032)
            stones.beam("soil", p, q, wide(x1) * 0.117, 0.182)
            for s in (-1, 1):
                for i in (0.19, 0.84):
                    b = p.lerp(q, i) + Y * (s * 0.705)
                    detail.rod("gun", b, b + Z * 0.63, 0.071)
                    detail.rod("lamp", b + Z * 0.56, b + Z * 0.67, 0.078)
    inner = outer - 34 * tread - landing
    arc = [polar(a, radius(a, 44.57, 38.73) + 6.32, 0)[:2] for a in steps(pi / 8, -pi / 8, 24)]
    polygon = [(inner, -wide(inner)), (inner, wide(inner)), *arc]
    stones.prism("concrete", polygon, DECK - 0.82, DECK - 0.105)
    stones.prism("plaza", polygon, DECK - 0.105, DECK - 0.007)
    for sy in (-1, 1):
        for x in (49.8, 56.1, 60.26):
            stones.rod(
                "clad", (x, sy * (wide(x) - 1.74), -0.11), (x, sy * (wide(x) - 1.74), DECK - 0.81), 0.392, 16
            )
        # Leave the top of the transverse stair open between its own railings.
        railing(bars, loc(inner, sy, DECK), (59.943, sy * 18.57, DECK), foot=True)
        railing(bars, (55.286, sy * 18.81, DECK), (arc[0][0], sy * arc[0][1], DECK), foot=True)
    for x in (50.28, 56.87):
        stones.box("clad", x, 0, 2.32, 0.43, 27.7, 4.74)
    stones.box("wall", 56.8, 0, 2.37, 8.58, 26, 4.75)
    # Planted inset strips on both landings. Patch meshes are deliberately
    # uneven so the paired flights do not form mirror copies of single leaves.
    from random import Random

    rng = Random(8366)
    clumps = []
    for j in range(3):
        sprigs = Geo()
        for i in range(102):
            p = Vector((rng.uniform(-0.52, 0.52), rng.uniform(-0.515, 0.515), -0.058))
            r = rng.uniform(0, TAU)
            x, y = axes(r)
            d = x * rng.uniform(0.056, 0.173)
            tip = p + d + Z * rng.uniform(0.093, 0.221)
            centre = p + 0.48 * d + Z * 0.119
            mid = y * rng.uniform(0.018, 0.063)
            sprigs.quad("leaf" + str(rng.choice([0, 0, 2, 3, 3])), p, centre - mid, tip, centre + mid)
        clumps.append(sprigs.mesh(site, "台阶花池 · 地被 %d" % j))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for half in (0, 1):
                for j in range(12):
                    t = 0.069 + 0.866 * j / 11
                    x = outer - half * (17 * tread + landing) - 17 * tread * t
                    p = loc(x, 0.458, DECK * (half + t) / 2 + 0.096)
                    ob = site.place(STAIRS, "主阶花池", rng.choice(clumps), (sx * x, sy * p.y, p.z))
                    ob.rotation_euler.y = sx * 0.367
                    ob.scale = (0.604, wide(x) * 0.086, rng.uniform(0.77, 1.06))
    for name, g in (("34 级与平台", stones), ("扶手与平台护栏", bars), ("防滑条与踏步拼缝", detail)):
        ob = site.part(STAIRS, "东阶 · " + name, g)
        site.place(STAIRS, "西阶 · " + name, ob.data, yaw=pi)


FACADE = 44.46


def entrance(g, theta):
    u, v = axes(theta)
    d = FACADE
    mid = d * u + DECK * Z

    def box(m, x, y, z, w, length, h):
        g.box(m, *(mid + x * u + y * v + z * Z), w, length, h, theta)

    for j in range(6):
        y = (j - 2.5) * 1.075
        box("glass", 0.15, y, 1.289, 0.038, 1.03, 2.534)
        for side in (-1, 1):
            box("al", 0.18, y + side * 0.508, 1.3, 0.113, 0.055, 2.59)
        for z in (0.072, 2.55):
            box("al", 0.182, y, z, 0.12, 1.065, 0.128)
        edge = y + (0.383 if j % 2 == 0 else -0.383)
        p = mid + u * 0.343 + v * edge
        g.rod("inox", p + Z * 0.84, p + Z * 1.62, 0.021, 12)
        for z in (0.926, 1.53):
            g.rod("inox", p + z * Z - 0.134 * u, p + z * Z, 0.021, 8)
        box("sill", 0.223, y, 0.224, 0.031, 1.025, 0.113)
        box("sill", 0.245, y, 1.151, 0.008, 1.031, 0.052)
    for side in (-1, 1):
        box("al", 0.173, side * 3.338, 1.395, 0.475, 0.186, 2.79)
        box("base", 0.204, side * 3.475, 0.149, 0.55, 0.231, 0.298)
    box("al", 0.203, 0, 2.731, 0.534, 6.864, 0.161)
    box("lamp", 0.278, 0, 2.622, 0.044, 6.682, 0.038)
    box("band", 0.83, 0, 0.01, 1.45, 6.5, 0.021)
    for j in range(21):
        box("gun", 0.241 + j * 0.06, 0, 0.024, 0.019, 6.29, 0.012)


def podium(site):
    ring, low, windows, canopy = Geo(), Geo(), Geo(), Geo()
    # A real hole remains in the floor plate under the stands and over the court.
    az = steps(0, TAU, 192)[:-1]

    def point(a, r, h):
        return polar(a, radius(a, 44.57, 38.73) + r, h)

    for offset, z1, z2, mat in (
        (6.42, DECK - 0.795, DECK - 0.15, "concrete"),
        (6.49, DECK - 0.15, DECK, "coping"),
    ):
        inner = [polar(t, radius(t, 31.64, 34.26), z1) for t in az]
        outer = [point(t, offset, z1) for t in az]
        delta = Z * (z2 - z1)
        ring.strip(mat, [inner, outer], closed=True)
        ring.strip(mat, [outer, [p + delta for p in outer]], closed=True)
        ring.strip(
            "plaza" if z2 == DECK else mat,
            [[p + delta for p in outer], [p + delta for p in inner]],
            closed=True,
        )
        ring.strip(mat, [inner, [p + delta for p in inner]], closed=True, flip=True)
    for k in range(24):
        theta = k * BAY
        front = k % 12 in (0, 1, 11)
        u, v = axes(theta)
        # Structural piers below the gallery are separate from the glass ground floor.
        for d in (-3.46, 4.61):
            base = point(theta + BAY / 2, d, -0.133)
            low.rod("clad", base, xy(base, DECK - 0.748), 0.474, 18)
            low.rod("base", base, xy(base, 0.318), 0.512, 18)
        for i in range(6):
            a, b = theta + BAY * (i / 6 - 0.5), theta + BAY * ((i + 1) / 6 - 0.5)
            p, q = point(a, -5.78, 0), point(b, -5.78, 0)
            low.beam("clad", p + Z * 0.474, q + Z * 0.474, 0.37, 1.172)
            low.beam("glass" if i in (1, 2, 3, 4) else "clad", p + Z * 2.64, q + Z * 2.64, 0.152, 3.19)
            low.beam("concrete", p + Z * 4.37, q + Z * 4.37, 0.368, 0.552)
            low.beam("al", p + Z, p + Z * 4.3, 0.126)
            low.beam("gun", p + Z * 3.42, q + Z * 3.42, 0.17, 0.093)
        if front:
            entrance(windows, theta)
        floor = polar(theta, FACADE, DECK)
        extent = FACADE * tan(BAY / 2)
        for i in range(6):
            a, b = theta + BAY * (i / 6 - 0.5), theta + BAY * ((i + 1) / 6 - 0.5)
            # Front doors occupy the lower band of the three central facets.
            if front:
                p, q = floor + v * extent * (i / 3 - 1), floor + v * extent * ((i + 1) / 3 - 1)
                z1, z2 = DECK + 2.798, 9.657
            else:
                p, q = point(a, 0, DECK), point(b, 0, DECK)
                z1, z2 = DECK, bottom(theta) + 0.581
            center = (z1 + z2) / 2
            windows.beam("glass", xy(p, center), xy(q, center), 0.078, z2 - z1)
            windows.beam("gun", xy(p, z1), xy(p, z2), 0.136, 0.097)
            windows.beam("gun", xy(p, z2 - 0.15), xy(q, z2 - 0.15), 0.15, 0.12)
            if not front:
                windows.beam("gun", xy(p, z1 + 0.32), xy(q, z1 + 0.32), 0.134, 0.108)
                windows.beam("base", xy(p, z1 + 0.124), xy(q, z1 + 0.124), 0.243, 0.248)
        if front:
            for sign in (-1, 1):
                a = sign * (extent + 3.476) / 2
                w = extent - 3.476
                p = floor + v * a
                windows.box("clad", *(p + Z * 1.417), 0.369, w, 2.834, theta)
                windows.box("base", *(p + 0.191 * u + 0.115 * Z), 0.027, w, 0.221, theta)
                for j in range(1, 5):
                    x = p + v * ((j / 5 - 0.5) * w) + 0.189 * u
                    windows.beam("base", x, x + Z * 2.804, 0.024)
                for j in range(1, 4):
                    windows.box("base", *(p + 0.188 * u + 0.692 * j * Z), 0.014, w, 0.014, theta)
                # Fluted pier cladding bridges the transom and the soffit.
                p = floor + v * (extent - 0.78) * sign + 0.13 * u
                windows.box("soffit", *(p + 0.083 * u + 1.995 * Z), 0.21, 1.576, 3.99, theta)
                for j in range(5):
                    q = p + 0.2 * u + (0.312 * j - 0.624) * v
                    windows.beam("sill", q, q + Z * 3.96, 0.048)
                if sign == 1 and k % 12 == 1 or sign == -1 and k % 12 == 11:
                    edge = floor + sign * extent * v
                    end = point(theta + sign * BAY / 2, 0, DECK)
                    for z in (1.0, 3.0):
                        windows.beam("clad", edge + z * Z, end + z * Z, 0.33, 2.003)
                for z in (DECK + 3.35, DECK + 3.92):
                    windows.beam("gun", xy(floor, z), xy(floor + v * extent * sign, z), 0.122, 0.069)
        # Support at every slot; slight outward inclination under the eaves.
        mid = theta + BAY / 2
        setback = 1.59 if abs(cos(mid)) > 0.92 else 0.855
        p = point(mid, -setback, DECK)
        q = point(mid, -setback + 0.087, bottom(mid) + 0.293)
        windows.rod("sill", p, q, 0.56, 18, 0.73)
        windows.rod("base", p, p + Z * 0.35, 0.614, 18)
        if not front:
            for a, b in zip(
                steps(theta - BAY / 2, theta + BAY / 2, 3), steps(theta - BAY / 2, theta + BAY / 2, 3)[1:]
            ):
                for z in (0, 0.34):
                    canopy.beam(
                        "sill", point(a, 1.067, bottom(a) + z), point(b, 1.067, bottom(b) + z), 1.98, 0.252
                    )
        if k % 12 not in (0, 1, 11, 6):
            path = steps(theta - BAY / 2, theta + BAY / 2, 2)
            for a, b in zip(path, path[1:]):
                railing(ring, point(a, 6.317, DECK), point(b, 6.317, DECK), foot=True)
    for base in (0, pi):
        for a, b in zip(
            steps(base - BAY * 1.5, base + BAY * 1.5, 24), steps(base - BAY * 1.5, base + BAY * 1.5, 24)[1:]
        ):
            p, q = point(a, 3.56, 9.73), point(b, 3.56, 9.73)
            for t in (a, (a + b) / 2):
                canopy.beam("gun", point(t, 0.064, 9.415), point(t, 3.51, 9.415), 0.015, 0.015)
            canopy.prism(
                "soffit", [p[:2], q[:2], point(b, -1.81, 0)[:2], point(a, -1.81, 0)[:2]], 9.42, 9.935
            )
            canopy.beam("al", p, q, 0.173, 0.602)
            canopy.beam("gun", p - Z * 0.222, q - Z * 0.222, 0.188, 0.034)
            for d in (0.43, 2.49):
                loc = point((a + b) / 2, d, 9.408)
                canopy.rod("gun", loc - Z * 0.023, loc + Z * 0.031, 0.116, 12)
                canopy.rod("lamp", loc - Z * 0.031, loc - Z * 0.022, 0.084, 12)
    site.part(PODIUM, "环形疏散平台 · 净空庭院", ring)
    site.part(PODIUM, "首层架空 · 外墙与柱脚", low)
    site.part(PODIUM, "二层门厅 · 六组玻璃门与五金", windows)
    site.part(PODIUM, "入口挑檐 · 压边及筒灯", canopy)
    great_stairs(site)


def wing_y(x):
    """Faceted inward elevation, rising into an oblique stone end wall."""
    return 44.55 + 0.00236 * max(0, x - 37) ** 2 + 0.00398 * max(0, 37 - x) ** 2


def wings(site):
    """Two pairs share their fan-shaped envelopes. Only the SE block has two levels."""
    shape, glass, top = Geo(), Geo(), Geo()
    roof_xy = [(x, wing_y(x)) for x in steps(12.4, 95.65, 21)]
    roof_xy.extend([(87.12, 72.23), (12.4, 72.23)])
    top.prism("roof", roof_xy, 11.71, 12.027)
    for p, q in zip(roof_xy, roof_xy[1:] + roof_xy[:1]):
        top.beam("clad", xy(p, 12.16), xy(q, 12.16), 0.32, 0.69)
        top.beam("sill", xy(p, 12.51), xy(q, 12.51), 0.365, 0.049)
    floor_xy = [(x, y) for x, y in roof_xy[:-2] if x < 92.73]
    floor_xy.extend([(92.8, wing_y(95.65)), (84.27, 72.23), (12.4, 72.23)])
    shape.prism("base", floor_xy, -0.14, 0.39)
    shape.prism("inner", roof_xy, 11.53, 11.7)
    for x in steps(14, 85, 12):
        top.beam("sill", (x, wing_y(x) + 0.38, 12.066), (x, 71.93, 12.066), 0.115, 0.099)
        shape.beam("gun", (x, wing_y(x) + 1, 11.19), (x, 71.77, 11.19), 0.374, 0.705)

    # Deep jambs, glazing recessed by 0.7 m, and a vent above the opening.
    def wall_bay(p, q, side=False, solid=False):
        a, b = Vector(xy(p, 0)), Vector(xy(q, 0))
        u = (b - a).normalized()
        v = Z.cross(u)
        length = (b - a).length

        def block(g, m, x0, x1, y0, y1, z0, z1):
            g.cube(
                m,
                a + u * ((x0 + x1) / 2) + v * ((y0 + y1) / 2) + Z * ((z0 + z1) / 2),
                u * (x1 - x0),
                v * (y1 - y0),
                Z * (z1 - z0),
            )

        if solid:
            block(shape, "clad", 0, length, -0.026, 0.665, 0.16, 11.79)
            return
        gap = min(length * 0.645, 5.041) if not side else length * 0.75
        x0, x1 = (length - gap) / 2, (length + gap) / 2
        for lo, hi in ((0, x0), (x1, length)):
            block(shape, "clad", lo, hi, -0.025, 0.92, 0.21, 11.744)
            block(shape, "base", lo, hi, -0.055, 0.927, -0.115, 0.518)
            for z in steps(1.21, 10.975, 10):
                block(shape, "base", lo, hi, -0.033, -0.022, z, z + 0.013)
            block(shape, "base", (lo + hi) / 2 - 0.009, (lo + hi) / 2 + 0.009, -0.036, -0.021, 0.52, 11.7)
        block(shape, "clad", x0, x1, -0.025, 0.926, 10.34, 11.741)
        block(shape, "base", x0, x1, -0.055, 0.928, -0.114, 0.722)
        block(glass, "glass", x0, x1, 0.727, 0.797, 0.72, 10.342)
        for x in steps(x0, x1, 4):
            block(glass, "gun", x - 0.049, x + 0.049, 0.57, 0.83, 0.685, 10.41)
        for z in (1.9, 3.4, 5.2, 7.65, 9.68, 10.15):
            block(glass, "gun", x0, x1, 0.588, 0.823, z, z + 0.089)
        for z in (5.1, 5.37, 5.63, 5.88):
            block(glass, "sill", x0, x1, 0.395, 0.62, z, z + 0.089)
        for z in (8.98, 9.18, 9.38, 9.58, 9.78, 9.98):
            block(glass, "gun", x0, x1, 0.48, 0.61, z, z + 0.061)

    bays = [12.4, 21.5, 31.1, 40.7, 50.3, 59.9, 69.5, 79.1, 88.7, 95.65]
    for k, (x, y) in enumerate(zip(bays[:-1], bays[1:-1])):
        wall_bay((x, wing_y(x)), (y, wing_y(y)), solid=k == 0)
    outer = steps(77.78, 12.4, 7)
    for x, y in zip(outer, outer[1:]):
        wall_bay((x, 72.23), (y, 72.23), True)
    # Horizontal external louvers along the north and south courts.
    for z in steps(1.16, 9.98, 24):
        shape.box("clad", 48.162, 72.433, z, 68.06, 0.50, 0.098)
    for x in steps(14.31, 82.06, 24):
        shape.box("sill", x, 72.51, 5.69, 0.125, 0.54, 10.73)
    wing_end(shape, glass)
    wing_access(shape, glass)
    for title, geo in (("训练馆石材与百叶", shape), ("训练馆深窗", glass), ("训练馆女儿墙与屋面", top)):
        me = geo.mesh(site, title)
        for sx, sy, name in ((1, 1, "东北"), (-1, 1, "西北"), (-1, -1, "西南"), (1, -1, "东南")):
            ob = site.place(WINGS, name + " · " + title, me)
            ob.scale = (sx, sy, 1)
    link = Geo()
    hall_digit(link)
    for sy in (-1, 1):
        vestibule(link, sy)
        for sx in (-1, 1):
            # Side stairs with a suspended concrete waist, an intermediate
            # landing and daylight underneath. Handrails meet the main deck.
            x = sx * 57.61
            y0, tread, flat = 20.18, 0.426, 2.976
            dy, rise = 17 * tread, DECK / 34
            link.box("clad", x, sy * 18.638, DECK - 0.347, 4.87, 3.12, 0.673)
            for k in (0, 1):
                a = y0 + k * (dy + flat)
                b = a + dy
                u, v = DECK * (1 - k / 2), DECK * (0.5 - k / 2)
                p, q = Vector((x, sy * a, u - 0.274)), Vector((x, sy * b, v - 0.274))
                link.beam("concrete", p, q, 4.85, 0.371)
                for j in range(17):
                    top = u - j * rise
                    y = sy * (a + tread * (j + 0.5))
                    link.box("tread", x, y, top - 0.130, 4.87, tread + 0.001, 0.26)
                    link.box("coping", x, y + sy * (tread / 2 - 0.027), top - 0.018, 4.9, 0.068, 0.047)
                for xx in (55.29, 59.94):
                    railing(link, (sx * xx, sy * a, u + 0.074), (sx * xx, sy * b, v + 0.077))
                    link.beam("coping", (sx * xx, sy * a, u - 0.13), (sx * xx, sy * b, v - 0.13), 0.204, 0.47)
                if not k:
                    link.box("clad", x, sy * (b + flat / 2), v - 0.249, 4.88, flat, 0.49)
                    for xx in (55.29, 59.94):
                        railing(link, (sx * xx, sy * b, v + 0.077), (sx * xx, sy * (b + flat), v + 0.074))
                        railing(
                            link,
                            (sx * xx, sy * (18.81 if xx < 57 else 18.57), DECK),
                            (sx * xx, sy * a, DECK + 0.074),
                        )
                    for xx in (55.71, 59.5):
                        link.rod(
                            "clad",
                            (sx * xx, sy * (b + flat * 0.6), -0.13),
                            (sx * xx, sy * (b + flat * 0.6), v - 0.39),
                            0.221,
                            16,
                        )
    link.prism("wall", [(12.92, -52.73), (87.04, -52.73), (85.62, -70.43), (12.92, -70.43)], 5.041, 5.437)
    site.part(WINGS, "副馆门厅与疏散通道", link)
    panels = Geo()
    # Small frame and bus bars in every panel. Five tables across the roof,
    # including two rows of modules per rack. All three arrays face south.
    for j in range(6):
        x = (j - 2.5) * 1.73
        for y in (-0.556, 0.556):
            panels.box("sill", x, y, 0.419, 1.72, 1.087, 0.067)
            panels.box("pv", x, y, 0.461, 1.669, 1.035, 0.022)
            for u in steps(-0.69, 0.69, 6):
                panels.box("bus", x + u, y, 0.475, 0.006, 1.02, 0.007)
            panels.box("bus", x, y, 0.475, 1.657, 0.013, 0.007)
        for y in (-0.83, 0.83):
            panels.box("gun", x, y, 0.176 - y * 0.089, 0.094, 0.085, 0.427 + y * 0.178)
            panels.box("base", x, y, -y * 0.179 + 0.028, 0.372, 0.276, 0.136)
        panels.box("gun", x, 0, 0.362, 0.099, 2.156, 0.091)
    me = panels.mesh(site, "光伏组件 · 12 块")
    for sx, sy in ((1, 1), (-1, 1), (-1, -1)):
        for row in range(5):
            for j in range(6):
                if sy == -1 and j < 2 and row in (1, 2):
                    continue
                x, y = sx * (21.81 + 10.53 * j), sy * (52.25 + row * 3.69)
                ob = site.place(WINGS, "太阳能阵列", me, (x, y, 12.036))
                ob.rotation_euler.x = 0.176


def plaza(site):
    g = Geo()
    for sx in (-1, 1):
        end = 132.65 if sx > 0 else 146.17
        width = 14.61 if sx > 0 else 16.37
        for left, right, depth in ((63.13, 77.86, 23.53), (77.86, 101.62, 41.17), (101.62, end, width)):
            g.box("plaza", sx * (left + right) / 2, 0, -0.097, right - left, depth * 2, 0.194)
        for j in range(1 + int((end - 78.3) / 3.28)):
            x = 78.3 + j * 3.28
            depth = 41.13 if x < 101.32 else width - 0.064
            g.box("band", sx * x, 0, 0.001, 0.405, depth * 2, 0.004)
            for y in (-9.32, 9.32):
                g.box("base", sx * x, y, 0.004, 0.403, 0.327, 0.003)
        for sy in (-1, 1):
            g.box("coping", sx * (end + 101.64) / 2, sy * (width + 0.099), -0.044, end - 101.64, 0.226, 0.165)
            g.box("band", sx * 82.61, sy * 20.48, 0.002, 37.87, 0.382, 0.009)
            g.box("band", sx * (end + 77.5) / 2, sy * 9.32, 0.001, (end - 77.5), 0.298, 0.007)
            g.box("plaza", sx * 96.66, sy * 54.05, -0.105, 5.68, 25.78, 0.209)
            g.box("plaza", sx * 56.43, sy * 42.076, -0.104, 74.82, 4.709, 0.206)
            g.box("plaza", sx * 74.55, sy * 31.66, -0.102, 3.498, 16.27, 0.202)
            g.box("band", sx * 74.55, sy * 32.44, 0.002, 3.513, 0.315, 0.009)
            g.box("plaza", sx * 57.65, sy * 39.18, -0.095, 5.11, 6.873, 0.202)
            # Side court and arcade paving, around the gallery columns.
            g.prism(
                "plaza",
                [
                    (sx * x, sy * y)
                    for x, y in (
                        (37.52, 5.7),
                        (63.14, 5.7),
                        (63.14, 23.55),
                        (51.63, 23.55),
                        (44.1, 26.9),
                        (29.0, 38.4),
                        (14.02, 40.1),
                        (14.02, 28.79),
                        (29.57, 17.6),
                        (37.52, 17.6),
                    )
                ],
                -0.15,
                -0.009,
            )
            if sy > 0:
                g.box("plaza", sx * 51.4, 0, -0.117, 24.3, 11.42, 0.216)
            for j in range(26):
                x = 78.97 + j * 1.976
                for y in (1.507, 1.773):
                    g.box("tread", sx * x, sy * y, 0.001, 1.964, 0.235, 0.006)
                for z in range(5):
                    g.box("coping", sx * x, sy * (1.421 + z * 0.101), 0.008, 1.903, 0.029, 0.012)
    site.part(FORECOURT, "东西广场 · 石带与内院步道", g)
    lamp = Geo()
    for m, lo, hi, r, r2 in (
        ("base", -0.126, 0.162, 0.336, 0.34),
        ("bronze", 0.162, 0.42, 0.312, 0.28),
        ("red", 0.42, 5.11, 0.26, 0.223),
        ("bronze", 5.11, 5.27, 0.262, 0.266),
        ("lamp", 5.27, 6.34, 0.248, 0.475),
        ("gun", 6.34, 6.43, 0.627, 0.62),
    ):
        lamp.rod(m, (0, 0, lo), (0, 0, hi), r, 24, r2)
    # Four narrow vertical reflectors sit inside bronze-coloured reveals.
    for theta in steps(0, TAU, 4)[:-1]:
        for m, margin, thickness, width in (
            ("bronze", 0.236, 0.042, 0.157),
            ("reflector", 0.26, 0.014, 0.092),
        ):
            p, q = polar(theta, margin + 0.025, 2.638), polar(theta, margin + 0.005, 4.653)
            lamp.beam(m, p, q, width, thickness, polar(theta, 1, 0))
            for z, r in ((2.638, margin + 0.025), (4.653, margin + 0.005)):
                lamp.rod(
                    m,
                    polar(theta, r - thickness * 0.5, z),
                    polar(theta, r + thickness * 0.5, z),
                    width / 2,
                    12,
                )
    for z in (5.008, 5.095, 5.189, 5.27):
        lamp.rod("al", (0, 0, z), (0, 0, z + 0.026), 0.287, 32)
    for j in range(8):
        z = 5.31 + j * 0.136
        lamp.rod("al", (0, 0, z), (0, 0, z + 0.032), 0.328 + j * 0.051, 24)
    for t in steps(0, TAU, 8)[:-1]:
        lamp.rod("bronze", polar(t, 0.26, 0.494), polar(t, 0.226, 5.083), 0.013, 5)
        lamp.rod("gun", polar(t, 0.305, 5.309), polar(t, 0.586, 6.346), 0.024, 6)
    me = lamp.mesh(site, "红柱庭灯 · 逐层遮光片")
    for sx in (-1, 1):
        for sy in (-1, 1):
            for x in (80.71, 89.01, 97.31, 105.61, 113.91):
                ob = site.place(FORECOURT, "庭灯", me, (sx * x, sy * 13.04, 0))
                if sx < 0:
                    # West plaza has red reflectors. Share the geometry.
                    for slot in ob.material_slots:
                        if slot.material == site.mats["reflector"]:
                            slot.link = "OBJECT"
                            slot.material = site.mats["red"]
    flag = Geo()
    for j in range(3):
        flag.box("tread", 128.42, 0, 0.059 + 0.118 * j, 3.47 - 0.58 * j, 10.06 - 0.58 * j, 0.118)
    flag.box("base", 128.42, 0, 0.487, 1.63, 8.19, 0.278)
    for k in (-1, 0, 1):
        y = 2.867 * k
        h = 17.2 - 1.07 * abs(k)
        for m, z0, z1, r, s in (
            ("sill", 0.622, 0.74, 0.298, 0.298),
            ("inox", 0.74, 1.442, 0.202, 0.136),
            ("inox", 1.44, h, 0.133, 0.062),
            ("bronze", h, h + 0.114, 0.093, 0.093),
        ):
            flag.rod(m, (128.42, y, z0), (128.42, y, z1), r, 24, s)
        flag.rod("wire", (128.27, y, 1.437), (128.327, y, h), 0.007, 6)
        flag.box("gun", 128.234, y, 1.534, 0.073, 0.036, 0.227)
    site.part("广场 · 东侧升旗台", "旗座与三根锥形钢管", flag)


def vestibule(g, sy):
    """Glazed entrances under the gallery at the two training-hall links."""

    def b(m, x, y, z, w, d, h):
        g.box(m, x, sy * y, z, w, d, h)

    b("clad", 0, 49.04, 2.62, 24.82, 4.67, 5.58)
    b("plaza", 0, 55.1, 0.133, 24.78, 16.93, 0.63)
    b("concrete", 0, 54.46, DECK - 0.331, 24.82, 15.72, 0.62)
    b("tread", 0, 54.46, DECK - 0.044, 24.8, 15.74, 0.088)
    b("plaza", 0, 45.17, DECK - 0.256, 15.65, 6.5, 0.502)
    b("soffit", 0, 56.1, 10.955, 24.83, 12.96, 0.575)
    b("band", 0, 62.4, 10.808, 24.83, 0.449, 0.145)
    b("wall", 0, 50.113, 8.23, 24.73, 0.28, 5.72)
    for x in (-11.92, -6.982, 6.982, 11.92):
        for y in (51.633, 57.987, 61.88):
            b("clad", x, y, 2.767, 0.526, 0.588, 4.76)
        b("wall", x, 56.67, 4.771, 0.526, 11.11, 0.611)
    # Corner returns, clear doors with shallow skirtings and paired pulls.
    for floor, depth, base, bays, spacing, top in (
        (0, 62.16, 0.45, 12, 1.143, 5.033),
        (1, 60.69, DECK, 20, 1.225, 10.688),
    ):
        for i in range(bays):
            x = (i - (bays - 1) / 2) * spacing
            door = (4 <= i < 8 or i in (0, 1, 10, 11)) if floor == 0 else (i < 4 or i >= 16)
            b("glass", x, depth, (base + top) / 2, spacing - 0.078, 0.048, top - base)
            b("gun", x - spacing / 2, depth, (base + top) / 2, 0.085, 0.139, top - base)
            for z in (base + 0.125, base + 2.59, base + 3.697):
                b("al" if z < base + 0.2 else "gun", x, depth, z, spacing, 0.144, 0.083)
            if door:
                for t in (-1, 1):
                    b("al", x + t * (spacing / 2 - 0.057), depth + 0.073, base + 1.303, 0.068, 0.077, 2.59)
                b("al", x, depth + 0.077, base + 2.546, spacing, 0.086, 0.098)
                b("sill", x, depth + 0.071, base + 1.192, spacing, 0.02, 0.063)
                b(
                    "inox",
                    x + (0.417 if i % 2 == 0 else -0.417),
                    depth + 0.182,
                    base + 1.23,
                    0.04,
                    0.041,
                    0.771,
                )
        b("gun", bays * spacing / 2, depth, (base + top) / 2, 0.086, 0.131, top - base)
    for side in (-1, 1):
        x = side * 9.62
        b("clad", x, 62.28, DECK - 0.28, 5.247, 0.719, 0.556)
        for j in range(34):
            z = (j + 1) * DECK / 34
            y = 73.78 - j * 0.307 - (0.98 if j > 16 else 0)
            b("tread", x, y, z / 2, 5.216, 0.307, z)
            b("coping", x, y + 0.137, z - 0.014, 5.22, 0.048, 0.034)
        b("base", x, 68.225, DECK / 4, 5.216, 1.012, DECK / 2)
        for xx in (7.14, 12.03):
            for y, z, t, h in (
                (73.92, 0.105, 68.71, DECK / 2 + 0.079),
                (68.71, DECK / 2 + 0.079, 67.733, DECK / 2 + 0.079),
                (67.733, DECK / 2 + 0.079, 62.518, DECK + 0.03),
            ):
                railing(g, (side * xx, sy * y, z), (side * xx, sy * t, h))
        for j in range(9):
            b("base", side * 12.369, 67.334, 0.893 + j * 1.19, 0.035, 9.762, 0.014)
    b("plaza", 0, 69.279, -0.078, 14.09, 11.97, 0.156)
    b("plaza", 0, 82.056, -0.078, 24.85, 16.234, 0.155)
    for j in range(3):
        z = 0.15 * (j + 1)
        b("tread", 0, 64.54 - j * 0.409, z / 2, 14.019, 0.412, z)
    for x in steps(-5.7, 5.7, 6):
        b("gun", x, 62.22, 4.909, 0.248, 0.256, 0.128)
        b("lamp", x, 62.22, 4.836, 0.184, 0.19, 0.023)
        for j in range(2):
            b("band", x, 67.1 + j * 3.7, 0.001, 1.82, 0.275, 0.003)


def wing_end(wall, frames):
    """The end leans away from the building. Recessed vent and side returns."""
    a = Vector((95.65, wing_y(95.65), 0))
    b = Vector((87.12, 72.23, 0))
    u = (b - a).normalized()
    n = u.cross(Z)
    long = (b - a).length
    lean = Z + X * (2.85 / 11.72)

    def loc(t, h, d=0):
        return a - X * 2.85 + lean * h + u * t + n * d

    def panel(g, m, s, e, z, h, d, thick):
        g.cube(m, loc((s + e) / 2, (z + h) / 2, d), u * (e - s), -n * thick, lean * (h - z))

    for left, right in ((0, 3.23), (long - 4.92, long)):
        panel(wall, "clad", left, right, 0.133, 11.743, -0.216, 0.477)
        for z in steps(0.661, 11.63, 11):
            panel(wall, "base", left, right, z, z + 0.014, 0.025, 0.016)
    panel(wall, "base", 0, long, -0.113, 0.54, -0.229, 0.529)
    panel(wall, "clad", 3.23, long - 4.92, 0.522, 1.38, -0.462, 0.974)
    panel(wall, "clad", 3.23, long - 4.92, 10.39, 11.777, -0.462, 0.974)
    panel(frames, "glass", 3.21, long - 4.88, 1.277, 10.515, -0.91, 0.086)
    for d in steps(3.25, long - 4.91, 5):
        panel(frames, "gun", d - 0.055, d + 0.055, 1.29, 10.58, -0.853, 0.205)
    for z in steps(1.42, 10.38, 10):
        panel(frames, "gun", 3.25, long - 4.91, z, z + 0.083, -0.827, 0.213)
    for z in steps(7.89, 10.33, 10):
        panel(frames, "sill", 3.25, long - 4.91, z, z + 0.048, -0.156, 0.38)
    for t in (3.23, long - 4.92):
        panel(wall, "clad", t - 0.124, t + 0.124, 1.34, 10.47, -0.429, 0.895)
    # Tapered returns end at the jamb of the last straight bay.
    for p0, t, normal in (((88.7, wing_y(88.7), 0), 0, Y), ((77.78, 72.23, 0), long, -Y)):
        p = Vector(p0)
        q, r = loc(t, 0), loc(t, 11.747)

        def vertex(s, h, p=p, q=q, r=r):
            return p.lerp(q.lerp(r, h / 11.747) - h * Z, s) + h * Z

        # The tilted end return is slightly warped. Segment both the stone
        # rainscreen and the concrete back to avoid a crease down the middle.
        for i in range(5):
            for j in range(12):
                for m, margin, inside, outside in (("base", 0, 0.667, 0.091), ("clad", 0.009, 0.098, 0.0)):
                    start, end = i / 5 + margin * 0.153, (i + 1) / 5 - margin * 0.153
                    lo, hi = 11.747 * j / 12 + margin, 11.747 * (j + 1) / 12 - margin
                    pts = [vertex(start, lo), vertex(end, lo), vertex(end, hi), vertex(start, hi)]
                    if t == long:
                        pts.reverse()
                    wall.add(
                        m,
                        [v + offset * normal for offset in (outside, inside) for v in pts],
                        [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)],
                    )


def hall_digit(g):
    """Small metal 2 on the west stone return, as seen in the works photograph."""
    start = Vector((-88.7, wing_y(88.7), 0))
    normal = Vector((-0.286, -0.958, 0))

    def pos(u, z):
        end = Vector((-92.8 - 2.85 * z / 11.72, wing_y(95.65), 0))
        return start.lerp(end, 0.697 - u * 0.218) + Z * z + normal * 0.058

    stroke = [(-0.5, 10.99), (0.5, 10.99), (0.5, 10.258), (-0.5, 10.258), (-0.5, 9.519), (0.5, 9.519)]
    for (a, z), (b, h) in zip(stroke, stroke[1:]):
        p, q = pos(a, z), pos(b, h)
        t = (q - p).normalized()
        g.beam("al", p - t * 0.084, q + t * 0.084, 0.168, 0.143, normal)


def wing_access(core, doors):
    """Glazed returns and actual wall openings into each training hall."""

    def slab(y0, y1, z0, z1):
        core.box("clad", 12.72, (y0 + y1) / 2, (z0 + z1) / 2, 0.692, y1 - y0, z1 - z0)

    slab(wing_y(12.4), 52.10, 0.16, 11.79)
    slab(57.39, 72.23, 0.16, 11.79)
    slab(55.04, 57.39, 0.16, 5.083)
    slab(52.1, 55.04, 0.16, 0.412)
    slab(52.1, 55.04, 3.21, 5.083)
    slab(52.1, 54.45, 5.083, 11.79)
    slab(54.45, 57.39, 5.083, 5.425)
    slab(54.45, 57.39, 8.22, 11.79)
    for y, z in ((53.57, 0.45), (55.92, 5.47)):
        core.box("coping", 12.702, y, z - 0.042, 0.861, 2.94, 0.084)
        for s in (-1, 1):
            doors.box("glass", 12.709, y + s * 0.699, z + 1.353, 0.041, 1.31, 2.706)
            for t in (0.055, 1.383):
                doors.box("al", 12.709, y + s * t, z + 1.377, 0.127, 0.103, 2.755)
            if z > 1.0:
                continue  # High sidelights except for the two-storey SE block.
            for x in (12.569, 12.849):
                doors.box("inox", x, y + s * 0.155, z + 1.164, 0.042, 0.043, 0.754)
                for h in (0.887, 1.427):
                    doors.box("inox", (x + 12.709) / 2, y + s * 0.155, z + h, 0.153, 0.042, 0.044)
        for h in (0.102, 2.348, 2.691):
            doors.box("sill", 12.711, y, z + h, 0.121, 2.937, 0.104)
