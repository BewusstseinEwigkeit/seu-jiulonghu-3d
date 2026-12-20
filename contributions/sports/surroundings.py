"""Host-only local context for the comparison cameras. Never linked into assembly."""

from math import cos, sin, hypot
from random import Random

from shapely import contains_xy, prepare
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union

from modules.campus import horizon, model, palette


def in_world(shape, pose):
    return rotate(translate(shape, *pose[:2]), pose[3], pose[:2], use_radians=True)


def build(opts, ways, omit):
    """Sample the same neighbours and lane coordinates for both variants."""
    gym, field = opts["gym"], opts["field"]
    centres = [Point(*p[:2]) for p in (gym, field)]
    domain = unary_union([p.buffer(536, quad_segs=16) for p in centres])
    width = {
        "footway": 3.97,
        "cycleway": 4.45,
        "service": 6.39,
        "path": 3.2,
        "primary": 17.7,
        "tertiary": 11.8,
        "secondary": 13.66,
        "motorway": 15.4,
        "motorway_link": 8.22,
    }
    lanes, walks, islands, marks = [], [], [], []
    # Campus and stand-alone assemblies share the origin, not the staging objects.
    model.reset()
    for key, (kind, _, tag, levels, xy) in ways.items():
        if key in omit:
            continue
        if kind == "lane":
            road = LineString(xy).intersection(domain).simplify(0.54)
            if road.is_empty:
                continue
            w = width.get(tag, 9.51)
            strip = road.buffer(w * 0.5, quad_segs=3, join_style=2)
            if w < 5 or tag == "pedestrian":
                walks.append(strip)
            else:
                lanes.append(strip)
                if w >= 9.5 and road.length > 41:
                    for i in range(3, int(road.length) - 4, 9):
                        a, b = road.interpolate(i), road.interpolate(i + 3.7)
                        marks.append(LineString([a, b]).buffer(0.058, cap_style=2))
            continue
        if kind not in ("block", "field", "lake"):
            continue
        obj = Polygon(xy).buffer(0).simplify(0.388)
        if obj.is_empty or not domain.intersects(obj):
            continue
        islands.append(obj)
        if kind == "block":
            horizon.building(obj, tag, levels, key)
        elif kind == "field":
            horizon.district("运动场", *obj.centroid.coords[0])
            horizon.sports(obj, tag)
    gym_site = Polygon(ways[omit[0]][-1]).buffer(0)
    track_site = in_world(box(-50.72, -89.70, 50.72, 89.70), field)
    islands.extend([gym_site, track_site])
    mask = unary_union(islands)
    roads = unary_union(lanes).difference(mask).simplify(0.12)
    walks = unary_union(walks).difference(mask.union(roads)).simplify(0.09)
    curb = roads.buffer(0.24, quad_segs=3).difference(unary_union([mask, roads, walks]))
    model.group("路缘与铺装")
    ground = model.G
    model.paving("asphalt", roads, ground - 0.029, 0.114)
    model.paving("path", walks, ground - 0.06, 0.078)
    model.paving("concrete", curb, ground + 0.011, 0.119)
    model.paving("cream", unary_union(marks).intersection(roads), ground - 0.025)
    # Form one stable batch per district, retaining the existing unitmesh convention.
    table = {}
    for key, batch in model.world["groups"].items():
        if not batch["surface"] and not batch["parts"]:
            continue
        table[key] = batch
        for row in batch["parts"] + batch["surface"]:
            opts.setdefault("palette", {})[row[0]] = palette.P[row[0]]
    opts["neighbours"] = table

    rng = Random(67104)
    block = unary_union([mask, roads, walks]).buffer(1.92, quad_segs=2)
    prepare(block)
    out = []

    # Slight jitter, deterministic scale and yaw. Centre lines of access paths
    # and the foreground of each entrance are kept clear.
    def tree(pose, x, y, h, level=1):
        a = pose[3]
        u = pose[0] + x * cos(a) - y * sin(a)
        v = pose[1] + y * cos(a) + x * sin(a)
        # Only low topiary is present on the landscaped central island.
        if hypot(u - gym[0] - 166, v - gym[1]) < 19.34:
            return
        if contains_xy(block, u, v):
            return
        if any(hypot(u - i, v - j) < max(3.3, h * 0.29) for i, j, _, _ in out):
            return
        out.append((round(u, 3), round(v, 3), round(h, 3), level))

    for s in (-1, 1):
        for w in (-1, 1):
            for j in range(5):
                tree(
                    gym,
                    s * (102 + 7.41 * j),
                    w * (29.7 + rng.uniform(-0.73, 0.92)),
                    rng.uniform(8.6, 12.9),
                    0,
                )
            for j in range(6):
                tree(gym, s * (101 + 7.93 * j), w * (54.5 + rng.uniform(-0.88, 0.61)), rng.uniform(8, 14))
            for j in range(7):
                tree(gym, s * (104 + 6.41 * j), w * 86 + rng.uniform(-1, 1), rng.uniform(8.5, 14))
            for j in range(9):
                tree(gym, s * (23 + 8.61 * j), w * (85.6 + rng.uniform(-0.48, 0.53)), rng.uniform(8.3, 12.3))
            for j in range(9):
                tree(gym, s * (139 + rng.uniform(-1, 1)), w * (26.5 + 7.6 * j), rng.uniform(7, 12.7))
            for i in range(7):
                tree(gym, s * (114 + rng.uniform(-2, 3)), w * (31 + 6.9 * i), rng.uniform(6.5, 11.7))
        for x in range(-65, 69, 7):
            tree(field, x + rng.uniform(-1, 1), s * rng.uniform(96.5, 103), rng.uniform(8.4, 15))
        for y in range(-89, 90, 7):
            tree(field, s * rng.uniform(54.6, 58.4), y + rng.uniform(-1, 1), rng.uniform(10.1, 15.8))
            tree(field, s * rng.uniform(62.7, 66), y + rng.uniform(-1.8, 1.8), rng.uniform(9.5, 14.5))
        for y in range(-107, 108, 8):
            tree(field, s * rng.uniform(81, 86.5), y + rng.uniform(-1.6, 1.6), rng.uniform(8, 15.5))
    for pose in (gym, field):
        for i in range(1140):
            x, y = rng.uniform(-273, 273), rng.uniform(-263, 263)
            if abs(x) < (152 if pose == gym else 94) and abs(y) < 108:
                continue
            if hypot(x, y) > 280:
                continue
            tree(pose, x, y, rng.uniform(7.1, 18.7), 2)
    # Clumps at the outer edges of the context, with no roots in roads or solids.
    for i in range(1900):
        x, y = rng.uniform(-517, 517), rng.uniform(-642, 454)
        if 248 < hypot(x, y) < 515 and hypot(x - 242, y + 364) > 253:
            tree(gym, x, y, rng.uniform(9.0, 21.0), 2)
    opts["planting"] = out
