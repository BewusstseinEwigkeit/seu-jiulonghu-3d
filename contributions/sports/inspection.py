"""Reject bad transforms, floating support plates and unseated fittings before saving a build."""

from math import pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from arena import DECK, SKIN, ROOF
from grounds import STAIRS, FORECOURT
from stands import FIXED, MOBILE, BOWL, FLOOR, PARQUET
from track import RUN
from training import EQUIP, ROOMS, UP, ZF, TWO_BASKET, TWO_SHUTTLE


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


class Surface:
    """Probe an individual structure in site-local metres. Ignore the dressing around it."""

    def __init__(self, ob, graph):
        self.name = ob.name
        self.tree = BVHTree.FromObject(ob, graph)
        self.relative = ob.matrix_local.inverted()

    def at(self, x, y, z, label="", tolerance=0.0005):
        here = self.relative @ Vector((x, y, z))
        hit = self.tree.ray_cast(here + Vector((0, 0, 0.049)), Vector((0, 0, -1)), 0.098)[0]
        require(
            hit is not None and abs(hit.z - here.z) < tolerance,
            f"{self.name}: {label} expected support at {here}, found {hit}",
        )


def validate(gym, field, plaza, asset):
    b = gym.b
    b.context.view_layer.update()
    graph = b.context.evaluated_depsgraph_get()

    def probe(site, folder, name):
        return Surface(site.bins[folder].objects[name], graph)

    for site in (gym, field, plaza):
        for ob in site.root.all_objects:
            if ob == site.anchor:
                continue
            require(ob.parent == site.anchor and ob.type == "MESH", ob.name)
            require(abs(ob.matrix_world.determinant()) > 1.0e-8, "Collapsed: " + ob.name)
    if asset:
        require(
            not any(ob.type in ("CAMERA", "LIGHT") for ob in b.context.scene.objects),
            "Preview equipment in assembly",
        )
    petals = gym.bins[SKIN].objects
    require(len(petals) == 24 and len({o.data for o in petals}) == 12, "Opposite shell bays must be linked")
    probe(gym, ROOF, "中心环 · 天窗").at(0, 0, 29.24)
    for side, sign in (("东", 1), ("西", -1)):
        stair = probe(gym, STAIRS, side + "阶 · 34 级与平台")
        for i in range(34):
            x = 77.52 - (i + 0.5) * 0.416 - (2.08 if i >= 17 else 0)
            for y in (-13.0, 0.0, 13.0):
                stair.at(x * sign, y, DECK * (i + 1) / 34, "step " + str(i + 1))
        stair.at(sign * 69.408, 0, DECK / 2, "landing")
    probe(gym, FLOOR, "枫木地板 · 比赛与缓冲区").at(0, 0, PARQUET)
    # Four corners inside every mounting plate. Probe the correct horizontal
    # tier even where a seat at an aisle is higher than the surrounding tread.
    north = probe(gym, BOWL, "北 · 端台与计分屏")
    south = probe(gym, BOWL, "南 · 端台与计分屏")
    seat_meshes = set()
    for group, stem, total in ((FIXED, "纵向看台 · 楼梯与分区", 2996), (MOBILE, "伸缩钢架 · 东西", 1480)):
        supports = (probe(gym, BOWL, "东 · " + stem), north, probe(gym, BOWL, "西 · " + stem), south)
        seats = gym.bins[group].objects
        require(len(seats) == total, group)
        for seat in seats:
            seat_meshes.add(seat.data)
            surf = supports[round(seat.rotation_euler.z * 2 / pi) % 4]
            for dx in (-0.115, 0.139):
                for dy in (-0.097, 0.097):
                    pt = seat.matrix_local @ Vector((dx, dy, 0))
                    surf.at(*pt, seat.name)
    require(len(seat_meshes) == 1, "Seats must use a single shared mesh")
    require(abs(min(v.co.z for v in next(iter(seat_meshes)).vertices)) < 1.0e-5, "Floating seat base")
    gym.anchor["seat_support_probes"] = 4 * (2996 + 1480)
    # Training equipment and lamps are all independent linked instances.
    modes = [gym.bins[tag] for tag in (TWO_BASKET, TWO_SHUTTLE)]
    require(
        sum(c.hide_render for c in modes) == 1 and all(c.hide_render == c.hide_viewport for c in modes),
        "Hall 2 must display exactly one layout",
    )
    equipment = [*gym.bins[EQUIP].objects, *modes[0].objects, *modes[1].objects]
    for prefix, total in (("羽毛球", 9), ("里场羽球", 4), ("训练篮架", 6), ("乒乓", 32), ("排球场", 1)):
        group = [o for o in equipment if o.name.startswith(prefix)]
        require(len(group) == total and len({o.data for o in group}) == 1, prefix)
    upper = probe(gym, ROOMS, "4 · 四间训练室与上层地胶")
    floor = probe(gym, ROOMS, "3 · 合成面层")
    for ob in equipment:
        if ob.name.startswith("乒乓"):
            for x in (-0.985, 0.985):
                for y in (-0.613, 0.613):
                    pt = ob.matrix_local @ Vector((x, y, 0))
                    upper.at(*pt, ob.name)
        if ob.name.startswith("羽毛球"):
            for x in (-3.05, 3.05):
                floor.at(ob.location.x + x, ob.location.y, ZF, ob.name)
    if not modes[1].hide_viewport:
        mats = probe(gym, TWO_SHUTTLE, "活动场垫、卷网与旧线底板")
        for ob in modes[1].objects:
            if ob.name.startswith("里场羽球"):
                for x in (-3.05, 3.05):
                    mats.at(ob.location.x + x, ob.location.y, ZF + ob.location.z, ob.name)
    upper.at(42, -64, UP)
    ground = probe(plaza, FORECOURT, "东西广场 · 石带与内院步道")
    lamps = [o for o in plaza.bins[FORECOURT].objects if o.name.startswith("庭灯")]
    require(len(lamps) == 20, "Lamp count")
    for lamp in lamps:
        ground.at(*lamp.location, lamp.name, tolerance=0.005)
    track = probe(field, RUN, "400 m 环道 · 内沿与草皮")
    for sign in (-1, 1):
        for y in (-52.49, 0, 52.49):
            track.at(33.99 * sign, y, 0.016)
        for x in (36.47, 40.0, 46.18):
            track.at(x * sign, 6, 0.055 if x < 36.5 else 0.0)
        for y in (-59.0, 71.0):
            track.at(-42, y, 0.0)
    print(
        "Sports checks OK. 4476 seats, 17904 plate probes, 68 steps, 4 practice halls and 2 playing surfaces."
    )
