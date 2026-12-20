"""Practice halls. Fit-out follows the May 2015 university programme.
Dimensions of equipment use standard playing sizes. The arrangement is inferred.
"""

from math import pi
from geometry import Geo, TAU, polar, steps
from grounds import wing_y

ROOMS = "馆 12 · 副馆场地"
EQUIP = "馆 13 · 训练设施"
TWO_BASKET = "馆 14A · 2 号里场 · 2015 篮球"
TWO_SHUTTLE = "馆 14B · 2 号里场 · 2023 羽球"
Y0 = 61.23
ZF = 0.45
UP = 5.47


def nets(n, width, z, delta, depth, pitch, colour):
    """Slightly parabolic head band with open mesh."""

    def level(x):
        return z - delta * (1 - (x * 2 / width) ** 2)

    for x in steps(-width / 2, width / 2, round(width / pitch)):
        n.rod(colour, (x, 0, level(x)), (x, 0, level(x) - depth), 0.0024, 4, smooth=False)
    for dz in steps(0, depth, round(depth / pitch)):
        points = [(x, 0, level(x) - dz) for x in steps(-width / 2, width / 2, 8)]
        for p, q in zip(points, points[1:]):
            n.beam("chalk" if dz == 0 else colour, p, q, 0.006, 0.041 if dz == 0 else 0.004)


def badminton(site, lines):
    court = Geo()

    def stroke(x, y, w, d):
        court.box("chalk", x, y, ZF + 0.001, w, d, 0.0018)

    for s in (-1, 1):
        for x in (2.57, 3.03):
            stroke(s * x, 0, 0.04, 13.4)
        for y in (1.98, 5.92, 6.68):
            stroke(0, s * y, 6.02, 0.04)
        stroke(0, s * 4.33, 0.04, 4.66)
        x = s * 3.05
        court.box("boot", x, 0, ZF + 0.098, 0.364, 0.534, 0.196)
        court.rod("al", (x, 0, ZF + 0.16), (x, 0, ZF + 1.55), 0.025)
    nets(court, 6.10, ZF + 1.55, 0.026, 0.76, 0.037, "dark")
    me = court.mesh(site, "羽毛球双打 · 13.40 m × 6.10 m")
    for j in range(9):
        site.place(EQUIP, "羽毛球 %02d" % (j + 1), me, (-18.43 - 7.826 * j, -Y0, 0))

    # The 2023 tournament photographs show loose green mats on a pale court.
    # Court count in this bay is an estimate. Both configurations are retained.
    g = Geo()
    g.box("wood", -65.49, Y0, 0.452, 31.46, 18.39, 0.006)
    for i in range(4):
        x = -53.755 - 7.826 * i
        g.box("pu", x, Y0, 0.458, 6.98, 15.37, 0.006)
        site.place(TWO_SHUTTLE, "里场羽球 %02d" % (i + 1), me, (x, Y0, 0.011))
    # Threaded dividers on weighted skids, between the two kinds of court.
    for y in (52.244, 56.738, 61.232, 65.726, 70.22):
        g.rod("boot", (-49.666, y, ZF), (-49.666, y, 4.96), 0.037, 10)
        g.box("boot", -49.666, y, 0.516, 0.425, 0.266, 0.132)
    g.rod("boot", (-49.666, 52.244, 4.954), (-49.666, 70.22, 4.954), 0.018, 8)
    for y in steps(52.244, 70.22, 242):
        g.rod("dark", (-49.666, y, 0.494), (-49.666, y, 4.941), 0.0022, 4, smooth=False)
    for z in steps(0.494, 4.941, 60):
        g.rod("dark", (-49.666, 52.244, z), (-49.666, 70.22, z), 0.0021, 4, smooth=False)
    site.part(TWO_SHUTTLE, "活动场垫、卷网与旧线底板", g)
    ob = site.place(TWO_SHUTTLE, "共用底线", lines, (-65.52, Y0, 0.005), pi / 2)
    ob.visible_shadow = False
    current = site.anchor["hall2_initial"]
    for tag, folder in (("2015", TWO_BASKET), ("2023", TWO_SHUTTLE)):
        col = site.group(folder)
        col.hide_viewport = col.hide_render = tag != current


def volleyball(site):
    court = Geo()

    def stripe(x, y, w, d):
        court.box("chalk", x, y, ZF + 0.001, w, d, 0.0016)

    stripe(0, 0, 9, 0.05)
    for s in (-1, 1):
        stripe(s * 4.475, 0, 0.05, 18)
        for y in (2.975, 8.975):
            stripe(0, s * y, 8.90, 0.05)
        x = s * 5.28
        court.rod("steel", (x, 0, ZF), (x, 0, ZF + 2.56), 0.045, 12)
        court.rod("boot", (x, 0, ZF), (x, 0, ZF + 1.81), 0.132, 16)
        court.rod("wire", (x, 0, ZF + 2.43), (0.92 * x, 0, ZF + 2.44), 0.0073)
        court.rod("chalk", (s * 4.5, 0, ZF + 1.43), (s * 4.5, 0, ZF + 3.23), 0.012)
        for i in range(4):
            court.rod("hoop", (s * 4.5, 0, 2.43 + ZF + i * 0.2), (s * 4.5, 0, 2.53 + ZF + i * 0.2), 0.013)
    nets(court, 9.75, ZF + 2.44, 0.01, 0.998, 0.10, "dark")
    site.part(EQUIP, "排球场 · 18 m × 9 m", court, (65.52, Y0, 0), pi / 2)


def basketball(site, lines):
    g = Geo()
    # Ceiling-hung units leave the space between consecutive courts free.
    for x in (-0.51, 0.51):
        g.beam("steel", (x, 13.17, 3.884), (x, 13.17, 10.8), 0.127)
        g.beam("steel", (x, 13.17, 5.32), (x, 15.61, 10.8), 0.092)
        g.beam("gun", (x, 12.85, 3.82), (x, 13.17, 3.83), 0.103)
    # Span the two lamp rails at Y=58.5 and Y=63.5. Top clevises meet
    # the roof soffit even where the basket is between two primary beams.
    for y in (13.17, 15.61):
        g.beam("gun", (-2.91, y, 10.84), (2.91, y, 10.84), 0.173, 0.203)
        for x in (-2.73, 2.73):
            g.box("steel", x, y, 11.223, 0.159, 0.15, 0.672)
            g.box("sill", x, y, 11.491, 0.377, 0.348, 0.106)
        for x in (-0.51, 0.51):
            g.box("sill", x, y, 10.711, 0.207, 0.24, 0.083)
    g.beam("gun", (-0.61, 13.17, 4.925), (0.61, 13.17, 4.925), 0.096)
    g.box("clear", 0, 12.811, 3.924, 1.8, 0.023, 1.05)
    g.box("boot", 0, 12.871, 3.39, 1.878, 0.146, 0.152)
    for x in (-0.88, 0.88):
        g.box("chalk", x, 12.788, 3.925, 0.044, 0.018, 1.05)
    for z in (3.432, 4.425):
        g.box("chalk", 0, 12.787, z, 1.76, 0.019, 0.045)
    for x in (-0.267, 0.267):
        g.box("chalk", x, 12.79, 3.721, 0.049, 0.015, 0.447)
    for z in (3.522, 3.924):
        g.box("chalk", 0, 12.79, z, 0.59, 0.015, 0.048)
    g.box("hoop", 0, 12.702, 3.474, 0.191, 0.249, 0.056)
    for j in range(32):
        p = polar(j * TAU / 32, 0.235, 3.49)
        q = polar((j + 1) * TAU / 32, 0.235, 3.49)
        p.y += 12.425
        q.y += 12.425
        g.rod("hoop", p, q, 0.01)
        if j % 2:
            continue
        for s in (-1, 1):
            u = polar((j + s * 4) * TAU / 32, 0.148, 3.082)
            u.y += 12.425
            g.rod("chalk", p, u, 0.0037, 4)
    me = g.mesh(site, "悬臂式篮板")
    for i, x in enumerate((33.61, -33.61, -65.52)):
        folder = EQUIP if i < 2 else TWO_BASKET
        line = site.place(folder, "训练篮球 %02d" % (i + 1), lines, (x, Y0, 0), pi / 2)
        line.visible_shadow = False
        for s in (-1, 1):
            site.place(folder, "训练篮架", me, (x, Y0, 0), s * pi / 2)


def table_tennis(site):
    table = Geo()
    # The court is local to each mesh, independent of room floor height.
    for s in (-1, 1):
        table.box("ping", 0.686 * s, 0, 0.737, 1.366, 1.525, 0.046)
        table.box("chalk", 1.36 * s, 0, 0.76, 0.02, 1.525, 0.001)
        table.box("chalk", 0, 0.7525 * s, 0.76, 2.74, 0.02, 0.001)
        table.box("gun", 0, s * 0.692, 0.669, 2.617, 0.052, 0.086)
        for k in (-1, 1):
            x, y = 0.985 * k, 0.613 * s
            table.box("gun", x, y, 0.367, 0.063, 0.062, 0.697)
            table.box("dark", x, y, 0.025, 0.107, 0.101, 0.05)
            table.beam("sill", (x, y, 0.11), (0.77 * x, y, 0.698), 0.036)
        table.box("gun", 0, 0.914 * s, 0.817, 0.019, 0.014, 0.198)
    table.box("chalk", 0, 0, 0.761, 2.712, 0.003, 0.001)
    table.box("ping", 0, 0, 0.83625, 0.005, 1.823, 0.1525)
    table.box("chalk", 0, 0, 0.906, 0.009, 1.829, 0.013)
    unit = table.mesh(site, "球台 · 2.740 m × 1.525 m")
    for j in range(16):
        for i in range(2):
            site.place(
                EQUIP,
                "乒乓 %02d" % (2 * j + i + 1),
                unit,
                (17.02 + 4.312 * j, -57.32 - i * 8.952, UP),
                pi / 2,
            )


def fit_out(site):
    """Columns, acoustic panelling, clerestories, room dividers and pendants."""

    def mirror(mesh, name, sx, sy):
        ob = site.place(ROOMS, name, mesh)
        ob.scale = (sx, sy, 1)
        return ob

    common = Geo()
    for x in (16.1, 21.5, 31.1, 40.7, 50.3, 59.9, 69.5, 79.1, 87.11):
        y0 = wing_y(x) + 1.04
        common.rod("wall", (x, y0, 0.397), (x, y0, 11.56), 0.34, 16)
        common.rod("base", (x, y0, 0.39), (x, y0, 0.621), 0.358, 16)
        common.beam("gun", (x, y0, 11.19), (x, 71.19, 11.19), 0.22, 0.643)
    for x in steps(19.22, 81.86, 10):
        common.beam("gun", (x, 52, 10.76), (x, 70.84, 10.76), 0.136, 0.114)
        for y in (53.5, 58.5, 63.5, 68.5):
            common.rod("gun", (x, y, 10.579), (x, y, 10.782), 0.039)
            common.rod("sill", (x, y, 10.61), (x, y, 10.332), 0.073, 12, 0.249)
            common.rod("ceiling", (x, y, 10.331), (x, y, 10.314), 0.198, 12)
    for y in (53.5, 58.5, 63.5, 68.5):
        common.box("gun", 50.82, y, 10.766, 69.74, 0.084, 0.132)
    for x in steps(14.89, 83.58, 10):
        common.box("wall", x, 71.014, 5.98, 0.461, 0.723, 11.239)
        common.box("wood2", x, 70.602, 1.727, 0.447, 0.114, 2.55)
    common.box("wall", 49.97, 70.936, 6.318, 71.02, 0.722, 3.091)
    common.box("wall", 49.94, 70.985, 10.968, 71.03, 0.727, 1.111)
    for j in range(10):
        x = 18.325 + 6.869 * j
        common.rod("wall", (x, 70.856, ZF), (x, 70.856, 11.56), 0.314, 16)
        common.rod("base", (x, 70.856, 0.43), (x, 70.856, 0.604), 0.323, 16)
        for a in (1.33, 2.576, 3.224, 4.229):
            common.box("gun", x, 71.308, a, 2.398, 0.127, 0.079)
        for s in (-1, 1):
            common.box("wall", x + s * 2.197, 70.965, 2.633, 2.08, 0.72, 4.374)
            common.box("wood2", x + s * 2.197, 70.573, 1.679, 2.049, 0.08, 2.45)
            common.box("base", x + s * 2.197, 70.521, 0.586, 2.067, 0.06, 0.243)
    mesh = common.mesh(site, "副馆 · 内衬及灯列")
    floor_xy = [(x, wing_y(x) + 0.339) for x in steps(12.72, 88.7, 18)]
    floor_xy.append((91.12, 52.671))
    floor_xy.extend([(83.36, 71.91), (12.72, 71.91)])
    greens = Geo()
    greens.prism("pu", floor_xy, 0.388, ZF)
    green = greens.mesh(site, "副馆 · 共用场地面层")
    for sx, sy, hall in ((1, 1, 1), (-1, 1, 2), (-1, -1, 3), (1, -1, 4)):
        mirror(mesh, f"{hall} · 训练馆内衬与吊灯", sx, sy)
        if hall in (1, 4):
            wood = mirror(green, f"{hall} · 运动木地板", sx, sy)
            wood.material_slots[0].link = "OBJECT"
            wood.material_slots[0].material = site.mats["wood"]
        else:
            mirror(green, f"{hall} · 合成面层", sx, sy)
    g = Geo()
    # SE: four separated rooms along the ground-floor teaching corridor.
    for x in (14.04, 29.4, 48.86, 67.85):
        g.box("wall", x, -61.62, 2.728, 0.226, 17.94, 4.619)
        g.box("wood2", x + 0.136, -61.64, 1.518, 0.063, 17.92, 2.124)
    for a, b in zip((14.04, 29.4, 48.86, 67.85), (29.4, 48.86, 67.85, 86.35)):
        # Mirror wall, practice barre with brackets, base trim and ceiling grid.
        g.box("wood2", a + 0.187, -61.76, 2.135, 0.106, 14.65, 2.898)
        for i in range(8):
            g.box("mglass", a + 0.257, -68.074 + 1.804 * i, 2.151, 0.045, 1.796, 2.362)
        for height in (1.267, 1.524):
            g.rod("wood2", (a + 0.53, -68.85, height), (a + 0.53, -54.638, height), 0.038, 12)
            for y in steps(-68.51, -54.817, 6):
                g.rod("sill", (a + 0.229, y, height - 0.089), (a + 0.525, y, height - 0.089), 0.021, 8)
                g.rod("sill", (a + 0.525, y, height - 0.101), (a + 0.525, y, height - 0.022), 0.024, 8)
        for sy in (-1, 1):
            x = (a + b) / 2 + sy * (b - a) * 0.401
            g.box("dark", x, -52.981, 4.206, 0.326, 0.29, 0.681)
            for z, r in ((4.089, 0.109), (4.371, 0.067)):
                g.rod("gun", (x, -53.118, z), (x, -53.153, z), r, 16)
        g.box("wall", (a + b + 2.647) / 2, -52.81, 2.738, b - a - 2.645, 0.167, 4.623)
        g.box("glass", a + 1.337, -52.81, 1.75, 2.601, 0.104, 2.6)
        g.box("wall", a + 1.337, -52.81, 4.028, 2.75, 0.173, 2.01)
        for x in (a + 0.143, a + 1.353, a + 2.596):
            g.box("al", x, -52.81, 1.756, 0.081, 0.19, 2.62)
        for y in steps(-68.3, -54.97, 4):
            for x in steps(a + 2.049, b - 2.276, 4):
                g.box("sill", x, y, 4.943, 1.315, 0.247, 0.074)
                g.box("ceiling", x, y, 4.891, 1.251, 0.179, 0.034)
    # Suspended ceilings match the photographed two-storey teaching rooms.
    for z in (5.004, 10.916):
        g.box("ceiltile", 49.271, -61.719, z, 72.528, 17.681, 0.063)
        for x in steps(13.02, 85.514, 76):
            g.box("sill", x, -61.727, z - 0.036, 0.012, 17.562, 0.014)
        for y in steps(-70.52, -52.895, 19):
            g.box("sill", 49.265, y, z - 0.041, 72.632, 0.012, 0.011)
    for dy in (-0.155, 0.155):
        for x in (12.569, 12.849):
            g.box("inox", x, -55.92 + dy, 6.634, 0.042, 0.043, 0.754)
            for z in (6.357, 6.897):
                g.box("inox", (x + 12.709) / 2, -55.92 + dy, z, 0.153, 0.042, 0.044)
    # As in the reference the upper floor reads as one open training room.
    g.box("rust", 49.301, -61.64, 5.4535, 72.54, 17.41, 0.033)
    g.box("wall", 49.324, -52.784, 6.122, 72.57, 0.153, 1.37)
    g.box("wall", 49.324, -52.784, 10.532, 72.57, 0.153, 1.857)
    g.box("wood2", 49.324, -52.901, 6.144, 72.57, 0.108, 1.363)
    for x in steps(13.155, 85.45, 10):
        g.box("wall", x, -52.824, 8.203, 0.392, 0.411, 2.81)
    for i in range(10):
        x = 16.77 + i * 7.2295
        g.box("glass", x, -52.765, 8.203, 6.871, 0.059, 2.81)
        for xx in steps(x - 3.419, x + 3.419, 6):
            g.box("gun", xx, -52.806, 8.202, 0.063, 0.109, 2.831)
        for z in (6.829, 8.691, 9.562):
            g.box("gun", x, -52.809, z, 6.899, 0.13, 0.081)
    for x in steps(13.084, 85.524, 84):
        g.box("base", x, -52.96, 6.155, 0.013, 0.018, 1.315)
    site.part(ROOMS, "4 · 四间训练室与上层地胶", g)


def build(site, lines):
    fit_out(site)
    basketball(site, lines)
    volleyball(site)
    badminton(site, lines)
    table_tennis(site)
