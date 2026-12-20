"""Twenty-four folded metal bays around the competition hall and its radial roof."""

from math import hypot, pi, sin, cos, radians
from geometry import Geo, Z, TAU, axes, polar, steps

BAY = TAU / 24
HALF = radians(6.08)
DECK = 5.435
SKIN = "馆 01 · 银色折瓣及采光缝"
FRAME = "馆 02 · 异形钢柱与轮辐张弦梁"
ROOF = "馆 03 · 金属屋面及采光顶"
PODIUM = "馆 04 · 架空基座与门厅"


def radius(a, rx=50.08, ry=44.28):
    """Polar angle, not ellipse parameter. Approximation to the four-centre curves."""
    return 1 / hypot(cos(a) / rx, sin(a) / ry)


def bottom(a):
    return 6.62 + 3.28 * abs(cos(a)) ** 5


def curve(t, a, outset=0):
    """Ruled lower skirt and cubic shoulder; offset along the meridian normal."""
    r = radius(a)
    h = bottom(a)
    if t <= 0:
        dr, dz = 3.50, 20.29 - h
        x, z = t * dr, 20.29 + t * dz
    else:
        u = 1 - t
        x = 3 * u * u * t * 1.38 - 3 * u * t * t * 1.42 - t**3 * 7.18
        z = 20.29 * u**3 + 3 * u * u * t * 24.57 + 3 * u * t * t * 27.35 + t**3 * 28.76
        dr = 3 * (u * u * 1.38 - 2 * u * t * 2.80 - t * t * 5.76)
        dz = 3 * (u * u * 4.28 + 2 * u * t * 2.78 + t * t * 1.41)
    d = hypot(dr, dz)
    return polar(a, r + x + outset * dz / d, z - outset * dr / d)


def roofline(a, dist):
    return 26.42 + 2.08 * (1 - (dist / (radius(a) - 5.85)) ** 2)


def path_solid(g, mat, a, width, depth, offset, samples):
    """A real, continuous raised seam with a flat folded crown and two returns."""
    u = axes(a)[1] * (0.5 * width)
    rows = []
    for t in samples:
        low = curve(t, a, offset)
        high = curve(t, a, offset + depth)
        rows.append((low - u, high - u, high + u, low + u))
    start = len(g.coords)
    g.strip(mat, rows, closed=True)
    g.face(mat, range(start + 3, start - 1, -1))
    g.face(mat, range(len(g.coords) - 4, len(g.coords)))


def skin(site, study=False):
    profile = [-1, -0.65, -0.33, 0, *steps(0, 1, 16)[1:]]
    structural = [-1, -0.74, -0.47, -0.22, 0, 0.21, 0.43, 0.67, 0.85, 1]
    for k in range(3 if study else 12):
        a = BAY * k
        g, f = Geo(), Geo()
        aa = steps(a - HALF, a + HALF, 21)
        # Separate coil widths give low-contrast variation across the standing seams.
        for i, (u, v) in enumerate(zip(aa, aa[1:])):
            shade = ("zinc", "zinc", "zinc2", "zinc", "zinc3", "zinc", "zinc")[(k + i) % 7]
            g.strip(shade, [(curve(t, u), curve(t, v)) for t in profile], smooth=True)
        for i, t in enumerate(aa):
            main = i % 7 == 0
            path_solid(
                g,
                "sill" if main else "rib",
                t,
                0.132 if main else 0.035,
                0.127 if main else 0.046,
                -0.012,
                profile,
            )
            if main:
                path_solid(g, "gun", t - 0.0017, 0.028, 0.044, 0.016, profile)
        g.strip("inner", [[curve(t, u, -0.23) for u in aa] for t in profile], flip=True, smooth=True)
        # Folded edges enclose the panel. The glazed slot is recessed, not a black stripe.
        for side, u in ((1, aa[0]), (-1, aa[-1])):
            g.strip("sill", [(curve(t, u), curve(t, u, -0.23)) for t in profile], flip=side < 0)
            g.strip("inner", [(curve(t, u, -0.23), curve(t, u, -1.58)) for t in profile], flip=side < 0)
        for t in (-1, 1):
            g.strip("sill", [(curve(t, u), curve(t, u, -0.23)) for u in aa], flip=t == -1)
            g.strip("gun", [(curve(t, u, -0.23), curve(t, u, -1.58)) for u in aa], flip=t == -1)
        gap = a + BAY / 2
        lo, hi = aa[-1], a + BAY - HALF
        g.strip("slot", [[curve(t, u, -1.56) for u in steps(lo, hi, 4)] for t in profile], smooth=True)
        # Tiny tie plates cross the two expanded metal joints on each bay.
        for j in (7, 14):
            for t in (-0.92, -0.36, 0.05, 0.44, 0.83):
                p = curve(t, aa[j], 0.133)
                v = axes(aa[j])[1] * 0.12
                g.beam("inox", p - v, p + v, 0.065, 0.035)
        for t in structural:
            knots = [curve(t, u, -0.35) for u in steps(aa[0], aa[-1], 3)]
            for u, v in zip(knots, knots[1:]):
                f.beam("steel", u, v, 0.145, 0.17)
            f.beam("gun", curve(t, lo, -1.51), curve(t, hi, -1.51), 0.089, 0.092)
        for i in (0, 7, 14, 21):
            u = aa[i]
            path_solid(f, "steel", u, 0.202, 0.225, -0.554, profile)
        for i, (t, w) in enumerate(zip(structural, structural[1:])):
            if i in (0, 3, 8):
                for j in (-1, 1):
                    f.rod("steel", curve(t, a + j * HALF, -0.42), curve(w, a + j * HALF / 3, -0.42), 0.056)
        # Inclined, boxed lattice columns sit between pairs of petals.
        for u in (lo, hi):
            path_solid(f, "gun", u, 0.23, 0.33, -1.98, profile)
            base = polar(u, radius(u) - 7.03, DECK)
            crown = curve(-1, u, -1.84)
            if abs(cos(u)) > 0.942:
                neck = polar(u, radius(u) - 7.03, 9.62)
                f.rod("steel", base, neck, 0.285, 14)
                f.rod("steel", neck, crown, 0.285, 14)
            else:
                f.rod("steel", base, crown, 0.285, 14)
        for i, (t, w) in enumerate(zip(structural, structural[1:])):
            for u, v in ((lo, hi), (hi, lo)):
                f.rod("sill", curve(t, u, -1.92), curve(w, v, -1.92), 0.075, 8)
            f.beam("steel", curve(t, lo, -1.91), curve(t, hi, -1.91), 0.167)
        head = polar(gap, radius(gap, 44, 38.4), 23.04)
        for t in (0.05, 0.67):
            f.rod("steel", head, curve(t, gap, -1.89), 0.19)
        for folder, title, mesh in ((SKIN, "直立锁边", g), (FRAME, "肋柱及背檩", f)):
            unit = mesh.mesh(site, f"{title} {k + 1:02d}")
            site.place(folder, f"{title} {k + 1:02d}", unit)
            if not study:
                site.place(folder, f"{title} {k + 13:02d}", unit, yaw=pi)


def roof(site):
    deck, beams, glass = Geo(), Geo(), Geo()

    def top(a, t):
        return polar(a, 5.82 + (radius(a, 44, 38.4) - 5.82) * t, 23.09 + 3 * (1 - t * t))

    def tie(a, t):
        return polar(a, 4.15 + (radius(a, 44, 38.4) - 4.15) * t, 23.09 - 5 * (1 - t * t))

    def surf(a, t, h=0):
        r = 5.94 + t * (radius(a) - 11.79)
        return polar(a, r, roofline(a, r) + h)

    for j in range(24):
        a = (j + 0.5) * BAY
        for u, v in zip(steps(0, 1, 12), steps(0, 1, 12)[1:]):
            beams.beam("steel", top(a, u), top(a, v), 0.36, 0.92)
            beams.rod("wire", tie(a, u), tie(a, v), 0.078)
        for t in (0.18, 0.38, 0.58, 0.78):
            beams.rod("steel", tie(a, t), top(a, t), 0.14, 10)
            beams.beam("steel", top(a, t), top(a + BAY, t), 0.21, 0.34)
            beams.rod("steel", tie(a, t), tie(a, t) + Z * 0.26, 0.182)
        for s in (-1, 1):
            beams.rod("sill", top(a, 0.78), top(a + s * BAY, 1), 0.085)
        beams.rod("steel", top(a, 0), tie(a, 0), 0.26, 12)
        for center, h in ((top, 0.93), (tie, 0.52)):
            beams.beam("al", center(a, 0), center(a + BAY, 0), 0.62, h)
            beams.rod("gun", center(a, 0), center(a, 0.055), 0.235)
        for t in steps(0.05, 0.94, 6):
            beams.beam("gun", top(a, t) + Z * 0.38, surf(a, t, -0.16), 0.115)
        if j % 2 == 0:
            angle = j * BAY
            p = surf(angle, 0.698)
            for t in (-1, 1):
                u, v = axes(angle)
                loc = p + v * t * 0.45
                deck.box("gun", *loc, 1.69, 0.15, 0.24, angle)
            deck.box("sill", *(p + Z * 0.315), 1.62, 1.16, 0.55, angle)
            deck.box("al", *(p + Z * 0.685), 1.86, 1.34, 0.174, angle)
            for z in (0.24, 0.36, 0.48):
                deck.box("gun", *(p + Z * z), 1.68, 1.21, 0.043, angle)

    # Roofing, radial standing seams and three raised maintenance rings.
    n = 24 * 14
    az = steps(0, TAU, n)[:-1]
    for mat, off in (("zinc2", 0), ("inner", -0.18)):
        deck.strip(
            mat,
            [[surf(a, t, off) for a in az] for t in steps(0, 1, 12)],
            closed=True,
            flip=off == 0,
            smooth=True,
        )
    for a in az:
        line = [surf(a, t, 0.023) for t in steps(0, 1, 7)]
        for p, q in zip(line, line[1:]):
            deck.beam("rib", p, q, 0.028, 0.051)
    for t in (0, 0.156, 0.443, 0.697, 1):
        deck.strip("sill", [[surf(a, t, h) for a in az] for h in (-0.22, 0.19)], closed=True)
        deck.strip(
            "al", [[surf(a, q, 0.192) for a in az] for q in (t - 0.004, t + 0.004)], closed=True, flip=True
        )
    for j in range(24):
        a = j * BAY
        pts = steps(a - HALF, a + HALF, 12)
        deck.strip("sill", [[surf(u, 0.935, -0.19) for u in pts], [curve(1, u, -0.14) for u in pts]])
    # The glazed crown actually lights the court. No opaque disc behind it.
    glass.strip("sill", [[polar(a, 5.98, h) for a in az] for h in (25.86, 28.78)], closed=True)
    for j in range(24):
        a, b = j * BAY, (j + 1) * BAY
        center = (0, 0, 29.16)
        p, q = polar(a, 5.98, 28.77), polar(b, 5.98, 28.77)
        glass.add("clear", [center, p, q], [(0, 1, 2)])
        glass.beam("al", center, p, 0.128, 0.21)
        glass.beam("al", p, q, 0.18, 0.18)
        glass.rod("steel", top(a + BAY / 2, 0), p, 0.105)
    glass.rod("al", (0, 0, 28.88), (0, 0, 29.24), 0.64, 24)
    for folder, name, g in (
        (ROOF, "折板屋盖与通风器", deck),
        (FRAME, "24 榀张弦梁 · 上弦与拉索", beams),
        (ROOF, "中心环 · 天窗", glass),
    ):
        site.part(folder, name, g)
