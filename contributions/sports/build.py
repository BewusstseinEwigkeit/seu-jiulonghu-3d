"""studio.py module. Host preparation and full invocations are in project.py."""

from pathlib import Path
import sys
from mathutils import Vector
from geometry import Site, Geo
from project import GYM, HALL, FIELD, OPT
from look import Palette


def baseline(site, batches, group):
    """Preserve the original world-coordinate surfaces and part transforms."""
    from mathutils import Euler

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "modules"))
    from campus_scene import unitmesh

    for key, batch in batches.items():
        g = Geo()
        for mat, coords, faces in batch["surface"]:
            g.add("old." + mat, coords, faces)
        for row in batch["parts"]:
            m, x, y, z, w, d, h = row[:7]
            a, rx, ry, n, _ = row[7:] or [0] * 5
            pts, faces = unitmesh(n)
            rot = Euler((rx, ry, a)).to_matrix()
            g.add(
                "old." + m,
                [Vector((x, y, z)) + rot @ Vector((i * w, j * d, k * h)) for i, j, k in pts],
                faces,
            )
        site.part(group, key, g)


def build(b, options):
    import arena
    import preview

    v = options["variant"]
    scene = b.context.scene
    scene.name = "九龙湖 · 体育场馆"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1
    mats = Palette(b, options)
    pose = options["gym"]
    if v == "before":
        old = Site(b, mats, "替换前 · horizon", (0, 0, 0, 0))
        baseline(old, options["batches"], "原体块")
    else:
        gym = Site(b, mats, HALL, pose)
        gym.anchor["way"] = GYM
        arena.skin(gym, study=v == "study")
        if v != "study":
            import grounds

            arena.roof(gym)
            grounds.podium(gym)
            grounds.wings(gym)
            plaza = Site(b, mats, OPT, pose)
            grounds.plaza(plaza)
            if v != "exterior":
                import stands
                import track

                gym.anchor["hall2_initial"] = options["hall2"]
                stands.build(gym)
                import inspection

                field = Site(b, mats, FIELD, options["field"])
                track.build(field)
                inspection.validate(gym, field, plaza, v == "asset")
    if "neighbours" in options:
        context = Site(b, mats, "91 预览 · 邻楼路网", (0, 0, 0, 0))
        baseline(context, options["neighbours"], "仓库周边 · 远景体块")
    if v != "asset":
        preview.setup(b, mats, options)
    preview.viewport(b, pose, v)
