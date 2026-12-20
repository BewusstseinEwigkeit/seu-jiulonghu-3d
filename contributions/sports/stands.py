"""Competition bowl: instanced fixed and retractable seating, lighting rig and parquet."""

from math import pi, sin, cos, asin, ceil
from mathutils import Vector
from geometry import Geo, Z, Y, TAU, steps, polar
from grounds import railing
from arena import DECK, radius

BOWL = "馆 07 · 看台与出入口"
FIXED = "馆 08 · 固定席"
MOBILE = "馆 09 · 伸缩席"
FLOOR = "馆 10 · 竞赛场与划线"
RIG = "馆 11 · 马道与照明"
PITCH = 0.526
BLOCK = 84 * PITCH + 2 * 1.32
LETTER = (
    ("011110", "110011", "110000", "011100", "000110", "100011", "011110"),
    ("111111", "110000", "110000", "111110", "110000", "110000", "111111"),
    ("110011", "110011", "110011", "110011", "110011", "110011", "011110"),
)


def place_chair(g):
    """One curved polypropylene shell; local -X faces the playing area."""
    # Closed, shaped seat/back in section, with a shallow dished centre.
    profile = [
        (-0.223, 0.414),
        (-0.202, 0.449),
        (-0.125, 0.447),
        (0.062, 0.426),
        (0.136, 0.448),
        (0.157, 0.485),
        (0.176, 0.716),
        (0.204, 0.815),
        (0.238, 0.823),
        (0.254, 0.804),
        (0.216, 0.472),
        (0.179, 0.415),
        (0.101, 0.383),
        (-0.196, 0.394),
    ]
    rows = []
    for t in (-1, -0.94, -0.75, -0.42, 0, 0.42, 0.75, 0.94, 1):
        pts = []
        for x, z in profile:
            edge = max(0, abs(t) - 0.77) / 0.23
            x = x + (0.044 * edge if x < -0.172 else 0) - (0.041 * t * t if z > 0.47 else 0)
            z = z + (0.02 * t * t if z < 0.48 else 0) - (0.045 * edge if z > 0.72 else 0)
            pts.append((x, t * 0.227, z))
        rows.append(pts)
    g.strip("blue", rows, closed=True, smooth=True)
    n = len(profile)
    g.face("blue", range(n - 1, -1, -1))
    g.face("blue", range(8 * n, 9 * n))
    g.box("gun", 0, 0, 0.365, 0.259, 0.31, 0.099)
    g.box("gun", 0.013, 0, 0.181, 0.087, 0.099, 0.342)
    g.box("gun", 0.012, 0, 0.024, 0.267, 0.208, 0.048)
    g.box("al", 0.243, 0, 0.719, 0.015, 0.115, 0.056)
    for sign in (-1, 1):
        g.rod("sill", (0.012, 0.082 * sign, 0.045), (0.012, 0.082 * sign, 0.063), 0.014, 6, smooth=False)


def letter(block, column, count, row):
    # Six columns by seven rows, expanded across three seating sectors.
    u = column - (count - 18) // 2 + (1 - block)
    v = (15 - row) * 7 // 12
    return 0 <= u < 18 and 0 <= v < 7 and LETTER[block][v][u // 3] == "1"


def seating(site):
    shell = Geo()
    place_chair(shell)
    chair = shell.mesh(site, "体育馆 · 注塑排椅母版")
    counts = {FIXED: 0, MOBILE: 0}
    orange = site.mats["orange"]
    placed = set()

    def seat(group, angle, x, y, z, accent=False):
        dx, dy = x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle)
        key = round(dx, 3), round(dy, 3), round(z, 3)
        if key in placed:
            raise ValueError("Duplicate chair")
        placed.add(key)
        counts[group] += 1
        ob = site.place(
            group, ("固" if group == FIXED else "移") + f"{counts[group]:04d}", chair, (dx, dy, z), angle
        )
        if accent:
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = orange

    structure, telescopes, rails = Geo(), Geo(), Geo()
    # 16 stepped tiers divided into three lettered sections. Two widened exits.
    aisles = []
    cursor = BLOCK / 2
    for index, count in enumerate((26, 32, 26)):
        start = cursor
        cursor -= count * PITCH
        if index != 2:
            aisles.append(cursor - 0.66)
        for row in range(16):
            x, z = 20.31 + 0.803 * row, DECK + row * 0.452
            blocked = 8 if row < 5 else (3 if row == 5 else 0)
            removed = blocked if index != 1 else 0
            length = (count - removed) * PITCH
            center = start - count * PITCH / 2 + (1 - index) * removed * PITCH / 2
            structure.box("base", x, center, z - 0.223, 0.804, length, 0.446)
            structure.box("concrete", x, center, z - 0.489, 0.811, length, 0.103)
            for i in range(count):
                if index == 0 and i >= count - removed or index == 2 and i < removed:
                    continue
                y = start - (i + 0.5) * PITCH
                for r in (0, pi):
                    seat(FIXED, r, x, y, z, letter(index, i, count, row))
        cursor -= 1.32
    for y in aisles + [-BLOCK / 2 - 0.64, BLOCK / 2 + 0.64]:
        for i in range(32):
            x = 19.91 + 0.4015 * (i + 0.5)
            z = DECK + 0.226 * i
            structure.box("concrete", x, y, z - 0.131, 0.402, 1.31, 0.262)
            structure.box("foul", x - 0.175, y, z + 0.003, 0.051, 1.076, 0.009)
        if abs(y) > 20:
            railing(rails, (20.13, y, DECK + 0.113), (32.47, y, DECK + 6.89))
    for side in (-1, 1):
        # The dark tunnel behind the seat cut-outs at the public concourse.
        y = side * (16 * PITCH + 1.32 + 4 * PITCH)
        structure.box("dark", 24.234, y, DECK + 1.12, 0.232, 4.28, 2.24)
        structure.box("wall", 22.01, y, DECK - 0.264, 4.39, 4.26, 0.526)
        for s in (-1, 1):
            h = y + s * 2.059
            railing(rails, (20, h, DECK), (23.81, h, DECK))
        # A short lintel ties the two sides of each exit to the raking slab.
        structure.box("base", 24.318, y, DECK + 1.973, 0.842, 4.325, 0.268)
        for s in (-1, 1):
            structure.box("base", 23.877, y + s * 2.131, DECK + 0.876, 0.241, 0.232, 1.996)
        structure.box("gun", 23.835, y, DECK + 2.068, 0.211, 1.062, 0.156)
    for i in range(23):
        w = 44.4 - i * 0.242
        structure.box("gun", 32.984, 0, DECK + 0.287 * i, 0.458, w, 0.298)
    # Rear booth above the top row.
    structure.box("sand", 34.82, 0, 14.117, 3.22, 16.4, 3.84)
    for j in range(8):
        structure.box("dark", 33.197, -6.4 + j * 1.825, 14.55, 0.069, 1.74, 1.18)
    structure.box("wall", 34.79, 0, 16.074, 3.41, 16.57, 0.173)
    # Openings in the front fascia lead to the side concourse.
    for j in (-1, 0, 1):
        y = j * (16.75 if j else 0)
        length = 14.8 if j else 16.588
        structure.box("wood2", 20.34, y, 2.733, 0.54, length, 4.691)
        structure.box("wall", 19.978, y, 4.946, 0.65, length, 0.899)
        railing(rails, (19.829, y - length / 2, DECK), (19.829, y + length / 2, DECK))
    for j in (-1, 1):
        y = j * 8.826
        structure.box("dark", 21.538, y, 2.424, 0.337, 1.084, 4.173)
        structure.box("wood2", 20.34, y, 4.782, 0.54, 1.124, 1.003)
    for i in range(8):
        x, z = 13.661 + i * 0.757, 0.612 + i * 0.486
        for j in (-1, 0, 1):
            yc = j * (20 * PITCH + 1.11)
            telescopes.box("gun", x, yc, z - 0.095, 0.752, 20 * PITCH, 0.19)
            telescopes.box("al", x - 0.381, yc, z - 0.13, 0.052, 20 * PITCH, 0.189)
            for k in range(20):
                y = yc + (k - 9.5) * PITCH
                for ang in (0, pi):
                    seat(MOBILE, ang, x, y, z)
            for dy in (-4.92, 0, 4.92):
                telescopes.box("gun", x + 0.19, yc + dy, (z + 0.44) / 2, 0.099, 0.089, z - 0.44)
        for side in (-1, 1):
            y = side * (10 * PITCH + 0.555)
            for k in (0, 1):
                telescopes.box("clad", x - 0.189 + k * 0.378, y, z - 0.32 + k * 0.235, 0.376, 1.109, 0.225)
    for name, g in (
        ("纵向看台 · 楼梯与分区", structure),
        ("伸缩钢架 · 东西", telescopes),
        ("侧看台护栏", rails),
    ):
        ob = site.part(BOWL, "东 · " + name, g)
        site.place(BOWL, "西 · " + name, ob.data, yaw=pi)

    ends = Geo()
    for row in range(5):
        x, z = 29.47 + 0.836 * row, DECK + 0.452 * row
        for side in (-1, 1):
            y0 = side * (12 * PITCH + 0.632)
            ends.box("base", x, y0, z - 0.245, 0.837, 24 * PITCH, 0.49)
            for j in range(24):
                for r in (pi / 2, -pi / 2):
                    seat(FIXED, r, x, y0 + (j - 11.5) * PITCH, z)
        for i in (0, 1):
            ends.box("clad", x - 0.209 + i * 0.418, 0, z - 0.286 + 0.226 * i, 0.418, 1.259, 0.252)
    ends.box("wood2", 29.365, 0, 2.76, 0.58, 27.74, 4.71)
    ends.box("wall", 29.22, 0, 5.04, 0.73, 27.82, 0.79)
    railing(ends, (29.03, -13.82, DECK), (29.03, 13.82, DECK))
    ends.box("sand", 34.89, 0, 10.509, 2.677, 25.93, 6.39)
    ends.box("base", 34.69, 0, 13.831, 3.334, 26.04, 0.344)
    for j in range(18):
        for z in (11.81, 12.64, 13.47):
            y = -12.14 + 24.28 * j / 17
            ends.rod("sill", (33.57, y, z), (33.358, y, z), 0.294, 16)
            ends.rod("dark", (33.408, y, z), (33.346, y, z), 0.227, 16)
    ends.box("gun", 34.38, 0, 16.07, 0.522, 14.41, 4.33)
    ends.box("screen", 34.089, 0, 16.07, 0.118, 14.19, 4.125)
    for row in range(8):
        n = 32 if row < 4 else 33
        x, z = 22.71 + row * 0.811, 0.612 + row * 0.486
        ends.box("gun", x, 0, z - 0.131, 0.811, n * PITCH, 0.262)
        ends.box("al", x - 0.392, 0, z - 0.128, 0.061, n * PITCH, 0.112)
        for j in range(n):
            for r in (pi / 2, -pi / 2):
                seat(MOBILE, r, x, (j - (n - 1) * 0.5) * PITCH, z)
        for y in (-8, 0, 8):
            ends.box("gun", x + 0.16, y, (z + 0.44) / 2, 0.105, 0.105, z - 0.44)
    ob = site.part(BOWL, "北 · 端台与计分屏", ends, yaw=pi / 2)
    site.place(BOWL, "南 · 端台与计分屏", ob.data, yaw=-pi / 2)
    if tuple(counts.values()) != (2996, 1480):
        raise ValueError(counts)
    site.anchor["fixed_seats"], site.anchor["mobile_seats"] = counts.values()


PARQUET = 0.45


def court(site):
    """North–south playing axis. Keep floor markings independent of the varnish."""
    floor, paint, hoop = Geo(), Geo(), Geo()
    perimeter = [polar(a, radius(a, 44.48, 38.68) - 5.53, 0)[:2] for a in steps(0, TAU, 144)[:-1]]
    floor.prism("concrete", perimeter, -0.18, 0.298)
    floor.prism("tread", perimeter, 0.298, 0.431)
    floor.box("wood", 0, 0, 0.371, 40.18, 58.29, 0.158)
    for side in (-1, 1):
        floor.box("wood2", side * 19.91, 0, 0.45, 0.21, 57.989, 0.05)
        for i in range(-6, 7):
            floor.box("sill", side * 12.72, 3.15 * i, 0.449, 0.155, 0.175, 0.013)
            floor.box("dark", side * 12.72, 3.15 * i, 0.456, 0.107, 0.123, 0.008)

    def line(x, y, w, d, z=0.452):
        paint.box("chalk", x, y, z, w, d, 0.0028)

    line(0, 0, 15.4, 0.05)
    paint.annulus("chalk", 0, 0, 0.454, 1.75, 1.8, 96)
    for side in (-1, 1):
        line(side * 7.525, 0, 0.05, 28.1)
        line(0, side * 14.025, 15, 0.05)
        yc = side * 12.425
        yft = side * 8.275
        line(0, yft, 4.9, 0.05)
        a = asin(6.575 / 6.725)
        cap = 3 * pi / 2 if side > 0 else pi / 2
        cutoff = 12.425 - 6.725 * cos(a)
        paint.annulus("chalk", 0, yc, 0.454, 6.70, 6.75, 76, cap - a, cap + a)
        paint.annulus("chalk", 0, yc, 0.454, 1.25, 1.30, 44, cap - pi / 2, cap + pi / 2)
        paint.annulus("chalk", 0, yft, 0.454, 1.75, 1.8, 56, cap - pi / 2, cap + pi / 2)
        for j in (-1, 1):
            line(j * 2.425, side * 11.15, 0.05, 5.70)
            line(j * 6.575, side * (14 + cutoff) / 2, 0.05, 14 - cutoff)
            line(j * 1.275, side * 12.6125, 0.05, 0.375)
            for d in (1.75, 2.6, 3.0, 3.85, 4.7):
                line(j * 2.506, side * (14 - d), 0.112, 0.05)
    site.part(FLOOR, "枫木地板 · 比赛与缓冲区", floor)
    markings = site.part(FLOOR, "篮球 · 28 m × 15 m 及三分弧", paint)
    markings.visible_shadow = False

    # One removable basketball standard; both ends use this same mesh.
    for x in (-0.525, 0.525):
        for y in (16.79, 18.63):
            hoop.rod("dark", (x - 0.078, y, 0.584), (x + 0.078, y, 0.584), 0.138, 14)
            hoop.box("gun", x, y, 0.72, 0.128, 0.199, 0.255)
        hoop.beam("al", (x, 18.6, 0.905), (x, 15.98, 3.898), 0.196, 0.235)
        hoop.beam("al", (x, 16.62, 1.26), (x, 15.98, 3.898), 0.228, 0.238)
        hoop.beam("al", (x, 15.98, 3.84), (x, 12.86, 3.84), 0.179, 0.182)
        hoop.beam("al", (x, 15.98, 2.97), (x, 13.1, 3.84), 0.11)
    hoop.box("gun", 0, 17.714, 0.828, 1.473, 2.6, 0.287)
    hoop.box("blue", 0, 17.62, 1.257, 1.479, 2.82, 0.786)
    hoop.box("blue", 0, 16.168, 1.691, 1.442, 0.491, 2.48)
    hoop.box("al", 0, 14.587, 3.844, 1.196, 2.709, 0.152)
    hoop.box("clear", 0, 12.809, 3.924, 1.8, 0.018, 1.05)
    for span, h, base in ((1.8, 1.05, 3.4), (0.59, 0.45, 3.45)):
        for x in (-1, 1):
            hoop.box("chalk", x * (span / 2 - 0.024), 12.798, base + h / 2, 0.049, 0.006, h)
        for z in (base + 0.024, base + h - 0.024):
            hoop.box("chalk", 0, 12.798, z, span - 0.098, 0.006, 0.049)
    for x in (-0.89, 0.89):
        hoop.box("al", x, 12.855, 3.93, 0.056, 0.089, 1.083)
    hoop.box("blue", 0, 12.842, 3.383, 1.86, 0.175, 0.135)
    hoop.box("hoop", 0, 12.774, 3.498, 0.193, 0.106, 0.164)
    hoop.box("hoop", 0, 12.682, 3.477, 0.147, 0.128, 0.032)
    center = Vector((0, 12.425, 3.49))
    for j in range(48):
        a, b = j * TAU / 48, (j + 1) * TAU / 48
        hoop.rod("hoop", center + polar(a, 0.235, 0), center + polar(b, 0.235, 0), 0.01, 10)
        if j % 4:
            continue
        for s in (-1, 1):
            path = [
                center + polar(a + s * k * TAU / 24, r, z)
                for k, (r, z) in enumerate(
                    ((0.235, 0), (0.191, -0.105), (0.164, -0.204), (0.144, -0.316), (0.142, -0.422))
                )
            ]
            for p, q in zip(path, path[1:]):
                hoop.rod("chalk", p, q, 0.0033, 5)
    ob = site.part(FLOOR, "北 · 可移篮架与网", hoop)
    site.place(FLOOR, "南 · 可移篮架与网", ob.data, yaw=pi)
    return markings.data


def catwalks(site):
    """Two transverse bridges and a perimeter gantry hung under the spokes."""
    rig, lens = Geo(), Geo()
    # A small flared reflector, a yoke and longitudinal cooling ribs.
    lens.rod("gun", (0, 0, -0.099), (0, 0, -0.283), 0.128, 16, 0.145)
    lens.rod("al", (0, 0, -0.28), (0, 0, -0.456), 0.135, 24, 0.284)
    lens.rod("ceiling", (0, 0, -0.456), (0, 0, -0.479), 0.242, 24)
    for s in (-1, 1):
        lens.box("gun", 0.17 * s, 0, -0.151, 0.031, 0.057, 0.309)
        lens.rod("inox", (0.115 * s, 0, -0.254), (0.194 * s, 0, -0.254), 0.045)
    lens.box("gun", 0, 0, -0.014, 0.389, 0.061, 0.053)
    unit = lens.mesh(site, "马道投光灯 · 母版")
    h = 17.45

    def run(p, q, lights):
        a, b = Vector((*p, h)), Vector((*q, h))
        v = Z.cross(b - a).normalized()
        n = ceil((b - a).length / 1.18)
        rig.beam("gun", a, b, 0.945, 0.086)
        for s in (-1, 1):
            A, B = a + 0.495 * s * v, b + 0.495 * s * v
            for z in (0, 0.917):
                rig.beam("steel", A + Z * z, B + Z * z, 0.079, 0.091)
            for z in (0.358, 0.631):
                rig.rod("al", A + Z * z, B + Z * z, 0.019, 5)
            rig.beam("gun", A - Z * 0.153, B - Z * 0.153, 0.118, 0.205)
            for j in range(n):
                x, y = A.lerp(B, j / n), A.lerp(B, (j + 1) / n)
                rig.beam("steel", x, x + Z * 0.914, 0.064)
                if j % 3 == 0:
                    rig.rod("wire", x, y + Z * 0.91, 0.023, 6)
        for j in range(lights):
            x = a.lerp(b, (j + 0.5) / lights)
            rig.beam("gun", x - v * 0.62 - Z * 0.27, x + v * 0.62 - Z * 0.27, 0.094, 0.069)
            site.place(RIG, "投光灯", unit, x - Z * 0.291)

    for s in (-1, 1):
        run((15.33 * s, -24.97), (15.33 * s, 24.97), 16)
        run((-15.33, 24.97 * s), (15.33, 24.97 * s), 10)
        run((-15.33, 5.364 * s), (15.33, 5.364 * s), 11)
        run((-33.45 * s, 5.364 * s), (-15.33 * s, 5.364 * s), 4)
    # The hanger tops follow the same parabolic profile as the roof members.
    for i in range(24):
        a = (i + 0.5) * TAU / 24
        d = min(15.33 / abs(cos(a)), 24.97 / abs(sin(a)))
        u = (d - 5.82) / (radius(a, 44, 38.4) - 5.82)
        p = polar(a, d, h)
        q = polar(a, d, 23.09 + 3 * (1 - u * u) - 0.38)
        for s in (-1, 1):
            x = Vector((s * 0.495, 0, 0)) if abs(p.x) > 15 else Vector((0, s * 0.495, 0))
            rig.rod("steel", p + x, q + 0.152 * x, 0.047)
        rig.rod("gun", q - 0.21 * Z, q + 0.19 * Z, 0.171)
    for x in (-5.8, 5.8):
        for y in (-5.364, 5.364):
            rig.rod("steel", (x, y, h), (x, y, 25.86), 0.049)
    # Hanging line arrays with a slight splay around the inner frame.
    for x in (-12.9, 12.9):
        for y in (-5.364, 5.364):
            for s in (-1, 1):
                rig.rod("wire", (x + s * 0.28, y, h), (x + s * 0.28, y, h - 1.11), 0.026)
            for i in range(5):
                loc = Vector((x, y, h - 1.12 - 0.246 * i))
                rig.box("dark", *loc, 0.766, 0.531, 0.235)
                rig.box("gun", *(loc - Y * (0.263 if y > 0 else -0.263)), 0.722, 0.019, 0.184)
    site.part(RIG, "17 m 马道 · 吊杆与扬声器", rig)


def circulation(site):
    floor, details = Geo(), Geo()
    # A ring with a rectangular opening keeps the court unobstructed.
    az = steps(0, TAU, 192)[:-1]
    inner, outer = [], []
    for a in az:
        d = min(19.96 / max(abs(cos(a)), 0.0001), 28.98 / max(abs(sin(a)), 0.0001))
        edge = radius(a, 31.64, 34.26)
        inner.append(polar(a, min(d, edge - 0.23), DECK - 0.41))
        outer.append(polar(a, edge, DECK - 0.41))
    floor.strip("concrete", [inner, outer], closed=True)
    floor.strip("concrete", [inner, [p + Z * 0.401 for p in inner]], closed=True, flip=True)
    floor.strip("tread", [[p + Z * 0.401 for p in outer], [p + Z * 0.401 for p in inner]], closed=True)
    # Open corners between transverse and side stands, including guardrails.
    for sx in (-1, 1):
        for sy in (-1, 1):
            railing(details, (sx * 19.994, sy * 24.716, DECK), (sx * 19.994, sy * 28.975, DECK))
            railing(details, (sx * 13.93, sy * 28.98, DECK), (sx * 19.994, sy * 28.98, DECK))
            for y in (25.2, 28.44):
                floor.box("wood2", sx * 20.22, sy * y, 2.604, 0.49, 0.59, 4.71)
            floor.box("wood2", sx * 20.22, sy * 26.82, 4.391, 0.49, 2.73, 1.193)
            floor.box("wood2", sx * 17.03, sy * 29.14, 2.731, 6.41, 0.432, 4.74)
            for j in range(7):
                details.box("bronze", sx * (14.3 + j * 0.883), sy * 28.914, 2.755, 0.046, 0.036, 4.614)
            # Lower steel support frames for the telescoping stands.
            for y in (5.871, 17.113):
                for i in (2, 4, 6):
                    x, z = 13.66 + i * 0.757, 0.498 + i * 0.486
                    details.beam(
                        "gun", (sx * x, sy * (y - 0.981), 0.451), (sx * x, sy * (y - 0.348), z), 0.069
                    )
            for a in (6.34, 10.93, 18.82):
                details.box("base", sx * 19.987, sy * a, 1.69, 0.148, 1.042, 2.467)
                details.box("red", sx * 19.899, sy * a, 1.61, 0.04, 0.914, 1.776)
                for z in (1.28, 2.1):
                    details.box("dark", sx * 19.87, sy * a, z, 0.027, 0.667, 0.671)
    site.part(BOWL, "内侧环廊与通道", floor)
    site.part(BOWL, "伸缩架斜撑与角部围栏", details)


def build(site):
    import training

    marks = court(site)
    seating(site)
    circulation(site)
    catwalks(site)
    training.build(site, marks)
