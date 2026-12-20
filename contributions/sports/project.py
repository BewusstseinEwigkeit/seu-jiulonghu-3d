"""Host-side build entry. Call from the repository root using host Python 3.12."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / ".runtime" / "sports"
CAMPUS = ROOT / "modules" / "campus"
WAYS = ROOT / "assets" / "校园远景.json"
NEAR = WAYS.with_name("九龙湖场地.json")
CATALOG = ROOT / "assets" / "CC0.json"
ASSETS = CATALOG.parent / "CC0"
GYM = "630686644"
TRACK = "630436323"
PITCH = "817128624"
GYM_POSE = [700.20125, -86.6, -5.56, -0.00200983065]
FIELD_POSE = [941.87238, -450.14379, -5.56, -0.0453325482]
HALL = "03A 九龙湖体育馆 · 630686644"
FIELD = "03B 梅园田径场 · 630436323 + 817128624"
OPT = "03C 体育馆广场 · 铺装与灯柱"


def survey():
    """Check both anchors against the shared GIS snapshot before construction."""
    from shapely.geometry import Polygon, LineString
    from course import perimeter, WEST_GATES, POST_OFFSET, POST_WIDTH, FENCE_X, FENCE_Y
    from shapely.affinity import rotate, translate
    from modules.campus import model

    data = json.loads(WAYS.read_text("utf8"))["ways"]
    for key, kind in ((GYM, "block"), (TRACK, "field"), (PITCH, "field")):
        if data[key][0] != kind:
            raise ValueError("Wrong way type: " + key)
    if data[TRACK][2] != "running" or data[PITCH][2] != "soccer":
        raise ValueError("Review field classification")
    gym, track, pitch = [Polygon(data[k][-1]) for k in (GYM, TRACK, PITCH)]
    for outline, pose in ((gym, GYM_POSE), (track, FIELD_POSE)):
        if abs(model.G - pose[2]) > 1e-6 or not outline.contains(model.Point(*pose[:2])):
            raise ValueError("Re-fit against updated campus coordinates")
    x, y, _, angle = FIELD_POSE

    def world(shape):
        return rotate(translate(shape, x, y), angle, (x, y), use_radians=True)

    from shapely.geometry import box

    oval = world(LineString([(0, -42.195), (0, 42.195)]).buffer(46.26, quad_segs=96))
    track_outer = world(Polygon(perimeter(0.41)))
    apron = world(box(-FENCE_X, -FENCE_Y, FENCE_X, FENCE_Y))
    posts = [
        world(
            box(
                -FENCE_X - POST_WIDTH / 2,
                g + s * POST_OFFSET - POST_WIDTH / 2,
                -FENCE_X + POST_WIDTH / 2,
                g + s * POST_OFFSET + POST_WIDTH / 2,
            )
        )
        for g in WEST_GATES
        for s in (-1, 1)
    ]
    if not track_outer.contains(pitch.centroid) or gym.intersects(track_outer):
        raise ValueError("Invalid track placement")
    for k in ("851764288", "300020024"):
        landmark = Polygon(data[k][-1])
        print(k, data[k][1], "outline separation (m)", round(landmark.distance(gym), 3))
    for k in ("300020028", "300020039", "300020044"):
        path = LineString(data[k][-1])
        gap = track_outer.distance(path)
        print(
            k,
            "axis to oval / full track / clipped at gate (m)",
            *[round(n, 3) for n in (oval.distance(path), gap, track_outer.distance(path.difference(apron)))],
        )
        if oval.distance(path) < 1.985 or track_outer.distance(path.difference(apron)) < 1.985:
            raise ValueError("Check footway " + k)
        if k != "300020039":
            crossing = path.intersection(apron.boundary)
            offset = min(post.distance(path) for post in posts)
            if crossing.is_empty or offset < 1.985 or path.intersects(track_outer):
                raise ValueError("Footpath does not terminate inside a gate " + k)
            print(k, "gatepost to footway edge (m)", round(offset - 1.985, 3))
        elif path.distance(apron) < 1.985:
            raise ValueError("North path intersects the perimeter fence")
    return data


def original(data):
    """Use the real upstream generators, including their current random seed and old line work."""
    from shapely.geometry import Polygon
    from modules.campus import horizon, model, palette

    old = {}
    colors = {}
    for k in (GYM, TRACK, PITCH):
        model.reset()
        typ, _, kind, levels, vertices = data[k]
        obj = Polygon(vertices).buffer(0).simplify(0.388)
        if typ == "block":
            horizon.building(obj, kind, levels, k)
        else:
            horizon.district("运动场", obj.centroid.x, obj.centroid.y)
            horizon.sports(obj, kind)
        batch = model.batch
        for row in batch["parts"] + batch["surface"]:
            colors[row[0]] = palette.P[row[0]]
        old[k] = batch
    return {"batches": old, "palette": colors}


def studio(*args):
    subprocess.run([sys.executable, "-B", "studio.py", *map(str, args)], cwd=ROOT, check=True)


def build(variant, hall2="2023"):
    sys.path.insert(0, str(ROOT))
    data = survey()
    opts = dict(variant=variant, gym=GYM_POSE, field=FIELD_POSE, hall2=hall2)
    files = [p for p in sorted(HERE.glob("*.py")) if p.name not in ("build.py", "test_sports.py")]
    files.extend(
        [
            WAYS,
            CAMPUS / "model.py",
            CAMPUS / "palette.py",
            CAMPUS / "horizon.py",
            ROOT / "modules" / "campus_scene.py",
        ]
    )
    if variant == "before":
        opts.update(original(data))
    if variant not in ("asset", "study"):
        from surroundings import build as surroundings

        near = json.loads(NEAR.read_text("utf8"))["ways"]
        for key, (kind, name, tag, levels, pts) in near.items():
            if kind in ("road", "building") and key not in data:
                data[key] = ["lane" if kind == "road" else "block", name, tag, levels, pts]
        surroundings(opts, data, (GYM, TRACK, PITCH))
        files.append(NEAR)
    if variant != "study":
        from assets.fetch import ensure

        ensure(ASSETS)
        opts["assets"] = str(ASSETS)
        files.extend([CATALOG, CATALOG.with_name("fetch.py")])
        files.extend(ASSETS / r["name"] for r in json.loads(CATALOG.read_text("utf8")))
    OUT.mkdir(parents=True, exist_ok=True)
    options = OUT / (variant + ".json")
    options.write_text(json.dumps(opts, ensure_ascii=False, sort_keys=True), "utf8")
    deps = [arg for p in files for arg in ("--input", p)]
    studio(
        "build",
        HERE / "build.py",
        OUT / (variant + ".blend"),
        "--options",
        options,
        "--kind",
        "asset" if variant == "asset" else "scene",
        *deps,
    )


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("variant", choices=["before", "study", "exterior", "after", "asset", "link"])
    args.add_argument(
        "--hall2",
        choices=["2015", "2023"],
        default="2023",
        help="Initial visible fit-out at the far end of hall 2",
    )
    parsed = args.parse_args()
    variant = parsed.variant
    if variant == "link":
        studio(
            "build",
            ROOT / "modules" / "assemble.py",
            OUT / "link.blend",
            "--kind",
            "asset",
            "--options",
            HERE / "assembly.json",
            "--input",
            OUT / "asset.blend",
        )
    else:
        build(variant, parsed.hall2)
