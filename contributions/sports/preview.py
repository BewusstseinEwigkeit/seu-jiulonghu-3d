"""Preview-only cameras, background, independent day/dusk lighting and planting."""

from math import radians, sin, cos, pi
from mathutils import Vector
from geometry import Geo, Site, Z, collection
from look import packed, animate

ENV = "90 预览 · 环境与机位"


def setup(b, mats, options):
    scene = b.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 12
    scene.frame_start = 1
    scene.frame_end = 2
    scene.cycles.samples = 64
    scene.cycles.seed = 1902
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.transmission_bounces = 6
    scene.cycles.sample_clamp_indirect = 6
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    root = collection(b, scene.collection, ENV)
    gym = Site(b, mats, "摄影 · 东门", options["gym"], root)
    world = scene.world = b.data.worlds.new("九龙湖 · 天光")
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")

    def cam(parent, name, loc, target, lens, shift=0):
        c = b.data.cameras.new(name)
        c.lens = lens
        c.sensor_width = 36
        c.sensor_fit = "HORIZONTAL"
        c.clip_start, c.clip_end = 0.07, 3800
        c.shift_y = shift
        c.passepartout_alpha = 1
        if b.data.objects.get(name):
            raise ValueError("Camera name already used: " + name)
        ob = parent.place("镜头 · 体育分区", name, c, loc)
        delta = Vector(target) - Vector(loc)
        ob.rotation_euler = delta.to_track_quat("-Z", "Y").to_euler()
        c.dof.focus_distance = delta.length
        return ob

    sun = b.data.lights.new("斜阳", "SUN")
    sun.angle = radians(0.8)
    sunlight = gym.place("日照 · 体育分区", "夕阳光源", sun, (0, 0, 60))
    if options["variant"] == "study":
        bg.inputs[0].default_value = (0.54, 0.69, 0.92, 1)
        bg.inputs[1].default_value = 0.84
        sun.energy = 3.5
        sunlight.rotation_euler = Vector((1.2, 0.37, 0.79)).to_track_quat("Z", "Y").to_euler()
        scene.camera = cam(gym, "足尺试段", (74, -4, 8), (46, 11, 17), 37)
    else:
        show(b, mats, options, gym, root, cam, nt, bg, sunlight)
    scene.frame_set(1)
    if options["variant"] != "study":
        from registration import verify_camera
        from hashlib import sha256
        import json

        b.context.view_layer.update()
        verify_camera(scene)
        cameras = {
            ob.name: [list(v) for v in ob.matrix_world]
            + [ob.data.lens, ob.data.sensor_width, ob.data.shift_x, ob.data.shift_y]
            for ob in scene.objects
            if ob.type == "CAMERA"
        }
        signature = json.dumps([scene.cycles.seed, cameras], sort_keys=True).encode()
        scene["camera_seed_sha256"] = sha256(signature).hexdigest()
        print("Sports cameras and seed:", len(cameras), scene["camera_seed_sha256"])


def viewport(b, pose, variant):
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type != "VIEW_3D":
            continue
        view = area.spaces.active
        view.clip_end = 2200
        view.clip_start = 0.08
        view.shading.type = "SOLID"
        view.shading.color_type = "MATERIAL"
        view.shading.show_cavity = True
        view.shading.cavity_type = "WORLD"
        view.overlay.show_overlays = False
        r = view.region_3d
        r.view_location = Vector(pose[:3]) + Z * 10
        r.view_distance = 171
        r.view_rotation = Vector((-1, 0.5, -0.35)).to_track_quat("-Z", "Y")
        if variant != "asset":
            r.view_perspective = "CAMERA"
            r.view_camera_zoom = 4


def show(b, mats, options, gym, root, cam, nt, bg, sunlight):
    """Two packed HDRIs from the repository's verified CC0 inventory."""

    def node(name, x, y):
        n = nt.nodes.new("ShaderNode" + name)
        n.location = (x, y)
        return n

    tc = node("TexCoord", -1518, 206)
    mix = node("MixRGB", -221, 226)
    lp = node("LightPath", -1466, -562)
    elevation = node("CombineXYZ", -1132, -675)
    bias = node("Math", -1357, -355)
    bias.operation = "MULTIPLY"
    bias.inputs[1].default_value = 0.255
    nt.links.new(lp.outputs["Is Camera Ray"], bias.inputs[0])
    nt.links.new(bias.outputs[0], elevation.inputs["Z"])
    upper = node("VectorMath", -1177, 445)
    upper.operation = "ADD"
    nt.links.new(tc.outputs["Generated"], upper.inputs[0])
    nt.links.new(elevation.outputs[0], upper.inputs[1])
    for i, (file, turn) in enumerate((("derelict_airfield_01_2k.hdr", 17), ("kloppenheim_06_2k.hdr", 99))):
        orient = node("Mapping", -875, 403 - 402 * i)
        orient.inputs["Rotation"].default_value = (0, 0, radians(turn))
        env = node("TexEnvironment", -581, 403 - 402 * i)
        env.image = packed(b, mats.path / file)
        nt.links.new(upper.outputs[0], orient.inputs[0])
        nt.links.new(orient.outputs[0], env.inputs[0])
        nt.links.new(env.outputs[0], mix.inputs[i + 1])
    # Keep the measured environment for illumination. Blend only distant camera
    # rays near the horizon into sky haze so that the HDRI's airstrip and distant
    # farm do not become fictitious campus buildings.
    separate = node("SeparateXYZ", -904, -402)
    nt.links.new(tc.outputs["Generated"], separate.inputs[0])
    vertical = node("MapRange", -614, -414)
    vertical.interpolation_type = "SMOOTHSTEP"
    vertical.inputs[1].default_value = 0.028
    vertical.inputs[2].default_value = 0.158
    vertical.inputs[3].default_value = 1.0
    vertical.inputs[4].default_value = 0.0
    nt.links.new(separate.outputs["Z"], vertical.inputs[0])
    visible = node("Math", -306, -316)
    visible.operation = "MULTIPLY"
    nt.links.new(lp.outputs["Is Camera Ray"], visible.inputs[0])
    nt.links.new(vertical.outputs[0], visible.inputs[1])
    sky = node("MixRGB", 42, 103)
    nt.links.new(visible.outputs[0], sky.inputs[0])
    nt.links.new(mix.outputs[0], sky.inputs[1])
    animate(sky.inputs[2], (1.05, 1.22, 1.385, 1), (1.55, 1.16, 0.89, 1))
    nt.links.new(sky.outputs[0], bg.inputs[0])
    bg.location = (299, 219)
    nt.nodes.get("World Output").location = (587, 219)
    animate(mix.inputs[0], 0, 1)
    animate(bg.inputs[1], 0.875, 0.526)
    sun = sunlight.data
    sun.color = (1, 0.512, 0.226)
    sun.angle = radians(1.16)
    az = radians(-139.6)
    sunlight.rotation_euler = Vector((cos(az), sin(az), 0.083)).to_track_quat("Z", "Y").to_euler()
    for frame, w in ((1, 0), (2, 3.1)):
        sun.energy = w
        sun.keyframe_insert(data_path="energy", frame=frame)
    b.context.scene.view_settings.exposure = -0.04
    import registration

    registration.camera(gym, cam)
    cam(gym, "东阶", (124.49, -1.49, 1.83), (0, 0, 7.2), 31.45, 0.067)
    b.context.scene.camera = cam(gym, "中轴", (125.1, 0, 1.61), (0, 0, 6.31), 32.29, 0.081)
    cam(gym, "西广场", (-132, 6.4, 2.1), (0, 0, 9.8), 36, 0.053)
    cam(gym, "檐口", (65, -13, 8.05), (45, -6, 10.65), 28, 0.045)
    cam(gym, "门廊", (54.6, -11, 7.04), (43, 1, 7.78), 30, 0.025)
    cam(gym, "鸟瞰", (257, -87, 204), (17, 0, 6), 33)
    cam(gym, "东南高点", (201, -71, 122), (0, -2, 6), 38)
    cam(gym, "校门轴线", (191, 0, 22), (0, 0, 8.1), 45)
    cam(gym, "环廊", (52, 3.6, 7.1), (40, 25, 7.39), 25, 0.062)
    cam(gym, "斜阳", (-120, -8.9, 2.05), (-28, 5, 10.06), 30, 0.065)
    cam(gym, "南翼", (87, -38.36, 1.8), (42, -46, 5.7), 29, 0.047)
    cam(gym, "台阶", (101, 20, 1.54), (38, -2, 9.1), 32, 0.045)
    cam(gym, "折瓣细部", (72, -29, 14.2), (42, -7, 18.65), 48, 0.061)
    cam(gym, "边廊", (65, 33, 2.83), (34, 4, 6.14), 35, 0.073)
    cam(gym, "正阶", (103.1, 0, 1.6), (0, 0, 15.41), 24.5, 0.034)
    cam(gym, "入口全景", (114.3, 0, 1.61), (0, 0, 16.01), 27.88, 0.013)
    cam(gym, "副馆", (-105, 26, 3.4), (-64, 50, 6.4), 29, 0.047)
    cam(gym, "木地板", (17.98, 52.73, 2.13), (57.43, 62.08, 4.27), 24, 0.025)
    cam(gym, "二号里场", (-84.32, 54.038, 2.1), (-53.14, 62.538, 3.166), 23, 0.007)
    cam(gym, "篮球副馆", (-17.69, 68.095, 2.12), (-50.47, 59.85, 4.51), 22, 0.012)
    cam(gym, "羽球", (-16.71, -53.2, 2.28), (-46.24, -61.3, 4.33), 20, 0.025)
    cam(gym, "训练镜", (45.9, -67.422, 1.997), (32.5, -59.385, 2.578), 21, 0.021)
    cam(gym, "乒乓", (14.1, -54.77, 6.993), (40.2, -62.8, 6.881), 21, 0.031)
    cam(gym, "副馆斜墙", (-109.4, 34.82, 2.75), (-84, 54.51, 5.17), 30, 0.029)
    cam(gym, "北侧", (-14, 152, 54), (0, 0, 2.9), 16.3, -0.006)
    cam(gym, "南侧", (-12, -171, 41), (0, 0, 4.7), 19, 0.01)
    cam(gym, "西侧", (-174, 0, 19), (0, 0, 8.2), 41)
    cam(gym, "西立面", (-242, -1, 38.1), (0, 0, 5.65), 45, 0.009)
    cam(gym, "北门", (5.8, 92, 3.8), (0, 50, 5), 25, 0.076)
    cam(gym, "南门", (-5.8, -91, 2.4), (0, -50, 5), 23, 0.058)
    cam(gym, "东广场", (144.2, -21.46, 2.12), (51, 2.3, 8.52), 33, 0.035)
    cam(gym, "西北高点", (-173, 178, 137), (0, 0, 6), 32)
    cam(gym, "看台", (31.32, 0, 13.16), (-5, 0, 8), 16)
    cam(gym, "西看台", (-30.19, -10.3, 13.26), (4, 1, 8.74), 18)
    cam(gym, "排椅", (21.56, -9.1, 7.61), (26.8, -16.47, 8.23), 35, 0.025)
    cam(gym, "中圈", (6.7, -8.96, 1.96), (-3, 8.46, 7.3), 17, 0.024)
    cam(gym, "张弦梁", (-3, -4, 1.8), (2, 6, 24), 14)
    field = Site(b, mats, "摄影 · 梅园", options["field"], root)
    cam(field, "田径场", (103, -19, 208), (0, 0, 0), 32)
    cam(field, "弯道", (40.2, -43.5, 1.28), (33.5, 11, 3), 29, -0.065)
    cam(field, "跨栏直道", (-39.58, 39.25, 0.52), (-41.72, -18.3, 2.64), 43, -0.077)
    cam(field, "替补席", (-43.4, 6, 1.5), (-49.4, 12, 1.26), 32)
    cam(field, "起跑", (-42.7, -31.9, 1.43), (-40.8, -51.0, 1.176), 31.6, -0.048)
    cam(field, "八道", (-45.64, -33.41, 1.32), (-39, -54, 1.2), 30, -0.059)
    cam(field, "内场低机位", (20.7, 52.06, 0.582), (6.75, 52.44, 1.81), 31, -0.033)
    cam(field, "颗粒", (-41.59, 55.49, 0.145), (-40.41, 53.615, 0.134), 35, -0.1)
    cam(field, "球门", (17, 61, 2.4), (-5, 48, 1.81), 34)
    if options["variant"] == "after":
        lamps = b.data.lights.new("场地反射补光", "AREA")
        lamps.energy = 2270
        lamps.color = (1.0, 0.915, 0.794)
        lamps.shape = "DISK"
        lamps.size = 4.9
        for x in (-8.4, 8.4):
            for y in (-18.4, -6, 6, 18.4):
                gym.place("试景 · 场灯", "球场灯组", lamps, (x, y, 16.21))
        clerestory(b, gym)
        practice = b.data.lights.new("训练场地补光", "AREA")
        practice.shape = "RECTANGLE"
        practice.size, practice.size_y = 16.0, 11.0
        practice.energy = 4750
        practice.color = (1, 0.923, 0.81)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for x in (25.0, 49.0, 73.0):
                    gym.place("试景 · 场灯", "副馆灯组", practice, (sx * x, sy * 61.0, 9.891))
        dance = b.data.lights.new("训练室补光", "AREA")
        dance.shape = "RECTANGLE"
        dance.size, dance.size_y = 11.53, 12.31
        dance.energy = 1760
        dance.color = (1, 0.916, 0.768)
        for x in (21.69, 39.09, 58.4, 76.84):
            gym.place("试景 · 场灯", "训练室灯组", dance, (x, -61.0, 4.731))
    haze(b, gym)
    distance_rings(b, gym)
    background(gym, field)
    garden(b, mats.path, gym, root, options)


def background(gym, field):
    """A temporary ground plane and small furnishings around the public streets."""
    g = Geo()
    g.box("grass", 0, -140, -0.29, 3400, 3400, 0.4)
    # Complete the two ends of the axial pedestrian plazas in the context too.
    for s in (-1, 1):
        end = 132.7 if s == 1 else 146.3
        g.box("plaza", s * (end + 98) / 2, 0, -0.108, end - 98, 29 if s == 1 else 32.4, 0.15)
    # The landscaped circle east of the hall, outside the scope of the asset.
    c = Vector((166.03, 0.34, 0))
    g.rod("coping", c - Z * 0.137, c + Z * 0.199, 15.87, 72)
    g.rod("grass", c + Z * 0.182, c + Z * 0.237, 15.53, 72)
    g.annulus("plaza", c.x, c.y, 0.24, 6.84, 9.45, 96)
    for i in range(4):
        a = i * pi / 2
        p = c + Vector((cos(a) * 12.23, sin(a) * 12.23, 0.257))
        g.box("tread", *p, 6.34, 2.84, 0.034, a)
    for i in range(45):
        a = i * 2 * pi / 45
        p = c + Vector((cos(a) * 13.11, sin(a) * 13.11, 0.277))
        if min(abs(cos(a)), abs(sin(a))) > 0.148:
            g.rod("leaf3", p - Z * 0.053, p + Z * 0.694, 1.78, 10, 1.288)
    g.box("plaza", 0, 89.992, -0.11, 24.79, 3.17, 0.145)
    # Crossings are kept separate from the contribution. No lane is re-routed.
    for s in (-1, 1):
        for i in range(13):
            x = 166 + (i - 6) * 0.756 + s * 1.862
            g.box("chalk", x, s * 29.4, -0.021, 0.421, 3.87, 0.004)
        for i in range(17):
            g.box("chalk", s * 33.7, s * (99.65 + (i - 8) * 0.936 + 1.58 * s), -0.022, 3.67, 0.427, 0.006)
        for y in (64.85, -74.13):
            g.box("road", s * 116.7, y + 7.293, -0.071, 30.94, 16.01, 0.056)
            for i in range(11):
                g.box("chalk", s * (103.0 + i * 2.742), y + 7.29, -0.035, 0.099, 5.1, 0.009)
    gym.part("试景 · 基底", "预览用基底与环岛", g)
    g = Geo()
    for i in range(14):
        g.box("chalk", -95.0 + (i - 6.5) * 0.646, -52.4, -0.024, 3.184, 0.34, 0.005, pi / 2)
    field.part("试景 · 基底", "梅园过街", g)


def garden(b, folder, gym, root, options):
    """CC0 plaza trees and low-cost planted belts, excluded from assembly."""
    import random

    rng = random.Random(631050)
    treefile = folder / "tree_small_02_1k.blend"
    with b.data.libraries.load(str(treefile), link=False, relative=True) as (src, dst):
        names = [n for n in ("tree_small_02_LOD1", "tree_small_02_LOD2") if n in src.objects]
        dst.objects = names
    if not names:
        raise ValueError("Tree source changed")
    trees = [x.data for x in dst.objects]
    for im in b.data.images:
        if im.source == "FILE" and im.users and not im.packed_file:
            name = im.filepath.replace(chr(92), "/").split("/")[-1]
            im.filepath = str(folder / "textures" / name)
            im.reload()
            im.pack()
            im.filepath = "//CC0/textures/" + name
    # Retain full-density CC0 meshes by the plaza. Distant crowns use a shared
    # branch model, not copies of half a million triangles per tree.
    trees = trees[:1] + [canopy(gym, j) for j in range(6)]
    planting = Site(b, gym.mats, "试景 · 行道树", (0, 0, options["gym"][2], 0), root)
    limits = []
    for me in trees:
        lo = min(v.co.z for v in me.vertices)
        hi = max(v.co.z for v in me.vertices)
        limits.append((lo, hi - lo))

    for x, y, height, level in options["planting"]:
        k = 0 if level == 0 else 1 + 3 * (level - 1) + rng.randrange(3)
        lo, dz = limits[k]
        s = height / dz
        ob = planting.place("试景 · 乔木", "树列", trees[k], (x, y, -0.16 - s * lo), rng.random() * 2 * pi)
        ob.scale = (s * rng.uniform(0.89, 1.27), s * rng.uniform(0.81, 1.18), s)
        ob.rotation_euler.x = rng.uniform(-0.071, 0.074)
        ob.rotation_euler.y = rng.uniform(-0.071, 0.074)
        ob.display_type = "TEXTURED"
    # Small textured hedge clusters are visible under the tilted handrails.
    shrub = []
    for n in range(3):
        g = Geo()
        for j in range(370):
            a = rng.uniform(0, 2 * pi)
            r = rng.random() ** 0.45
            h = (0.91 - 0.405 * r * r) * rng.uniform(0.39, 1.09)
            c = Vector((r * cos(a), r * sin(a), h))
            side = Vector((-sin(a), cos(a), rng.uniform(-0.43, 0.48))) * 0.086
            v = Vector((cos(a), sin(a), rng.uniform(-0.63, 1.58))) * 0.161
            g.add(
                "leaf" + str(rng.choice((0, 0, 2, 3, 1))),
                [
                    c - v,
                    c - 0.28 * v - side,
                    c + 0.4 * v - 0.76 * side,
                    c + v,
                    c + 0.4 * v + 0.76 * side,
                    c - 0.28 * v + side,
                    c + Z * 0.019,
                ],
                [(i, (i + 1) % 6, 6) for i in range(6)],
                True,
            )
        shrub.append(g.mesh(gym, "矮篱 · %d" % n))

    def crown(x, y, z, w, d, h):
        ob = gym.place("试景 · 矮篱", "灌木", rng.choice(shrub), (x, y, z), rng.uniform(-0.13, 0.13))
        ob.scale = (w, d, h)

    for s in (-1, 1):
        for t in (-1, 1):
            for j in range(39):
                crown(s * (101 + 0.85 * j), t * 25.6, -0.124, 0.757, 1.113, rng.uniform(0.68, 0.88))
            for j in range(25):
                crown(s * (25 + 2.4 * j), t * 78.4, -0.122, 1.58, 1.36, rng.uniform(0.71, 1.12))
    for i in range(14):
        a = i * pi / 7
        crown(166.03 + 11.7 * cos(a), 0.34 + 11.7 * sin(a), 0.63, 1.9, 1.91, 1.839)
    crown(166.03, 0.34, 0.4, 4.73, 4.73, 4.37)


def canopy(site, seed):
    """Distant foliage is real, tilted geometry; the lighting works from either side."""
    import random
    from geometry import axes, polar

    rng = random.Random(45580 + seed)
    g = Geo()
    lean = polar(seed * 2.4, 0.58, 7.8)
    trunk = [Vector((0, 0, 0)), Vector((0.035, 0.08, 2.7)), lean * 0.65, lean]
    for i, (p, q) in enumerate(zip(trunk, trunk[1:])):
        g.rod("bark", p, q, 0.215 - 0.058 * i, 9, 0.157 - 0.058 * i)
    far = seed >= 3
    count = 15 if far else 24
    spread = (1.42, 1.27, 1.09)[seed % 3]
    for i in range(count):
        t = i / count
        a = i * 2.39996 + rng.uniform(-0.48, 0.48)
        base = lean * (0.32 + 0.615 * t)
        fork = base + polar(a, rng.uniform(0.54, 1.45) * (1 - t * 0.61), rng.uniform(0.61, 1.62))
        g.rod("bark", base, fork, 0.092 - 0.037 * t, 6, 0.049)
        for j in range(4 if far else 6):
            ang = a + rng.uniform(-1.2, 1.2)
            end = fork + polar(ang, rng.uniform(0.98, 2.23) * spread * (1 - t * 0.38), rng.uniform(0.3, 1.9))
            g.rod("bark", fork, end, 0.044, 5, 0.014)
            tint = rng.choice([0, 0, 2, 2, 3, 1])
            for b in range(22 if far else 79):
                yaw = rng.random() * 2 * pi
                r = 1.26 * rng.random() ** 0.39
                pt = end + polar(yaw, r, rng.uniform(-0.81, 0.81))
                heading, cross = axes(yaw + rng.uniform(-1.4, 1.4))
                size = 1.87 if far else 0.878
                offset = size * (heading * rng.uniform(0.104, 0.217) + Z * rng.uniform(-0.153, 0.169))
                side = size * (cross * rng.uniform(0.055, 0.129) + Z * rng.uniform(-0.073, 0.065))
                tone = tint if b % 3 else rng.randrange(4)
                # A taper with a folded centre catches the rim light at dusk.
                # Distant groups use two triangles per leaf, the nearer ones six.
                col = "leaf" + str(tone)
                base, tip = pt - offset, pt + offset - Z * (0.13 * offset.length)
                if far:
                    g.quad(col, base, pt - side - 0.37 * offset, tip, pt + side - 0.28 * offset)
                else:
                    mid = pt + Z * 0.031
                    left, right = pt - 0.267 * offset, pt + 0.369 * offset
                    g.add(
                        col,
                        [
                            base,
                            left - side,
                            right - 0.723 * side,
                            tip,
                            right + 0.759 * side,
                            left + side,
                            mid,
                        ],
                        [(i, (i + 1) % 6, 6) for i in range(6)],
                        True,
                    )
    return g.mesh(site, "林带 · 共享冠层 %d" % seed)


def clerestory(b, gym):
    """Indirect wash at high glazed slots; excluded from the assembly file."""
    from arena import BAY, curve

    light = b.data.lights.new("侧窗反射", "AREA")
    light.shape = "RECTANGLE"
    light.size = 1.6
    light.size_y = 10.8
    light.color = (0.719, 0.856, 1)
    for t, energy in ((1, 1190), (2, 172)):
        light.energy = energy
        light.keyframe_insert(data_path="energy", frame=t)
    for i in range(24):
        a = (i + 0.5) * BAY
        pt = curve(-0.39, a, -2.29)
        ob = gym.place("试景 · 场灯", "侧窗柔光", light, pt)
        ob.visible_camera = ob.visible_glossy = ob.visible_transmission = False
        ob.rotation_euler = Vector((-cos(a), -sin(a), -0.19)).to_track_quat("-Z", "Y").to_euler()


def haze(b, gym):
    """A single thin, finite volume for atmospheric perspective in wide views."""
    mat = b.data.materials.new("预览 · 大气散射")
    mat.use_nodes = True
    nt = mat.node_tree
    out = nt.nodes.get("Material Output")
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    n = nt.nodes.new("ShaderNodeVolumeScatter")
    n.inputs["Color"].default_value = (0.728, 0.844, 1, 1)
    n.inputs["Density"].default_value = 0.00021
    n.inputs["Anisotropy"].default_value = 0.24
    nt.links.new(n.outputs[0], out.inputs["Volume"])
    gym.mats["air"] = mat
    geo = Geo()
    geo.box("air", 120, -150, 141, 1520, 1510, 303)
    ob = gym.part("试景 · 大气", "空气体积", geo)
    ob.display_type = "BOUNDS"


def distance_rings(b, gym):
    """Low, stylised distant ridges for horizon continuity. Not surveyed terrain."""
    from geometry import polar, steps, TAU

    # Layers are very far outside the fitted study area and only affect camera
    # rays. Use depth-separated contours, leaving all neighbouring geometry intact.
    for layer, (dist, day, evening) in enumerate(
        (
            (940, (0.256, 0.349, 0.377, 1), (0.295, 0.239, 0.22, 1)),
            (1360, (0.457, 0.587, 0.688, 1), (0.527, 0.419, 0.342, 1)),
            (1950, (0.69, 0.815, 0.938, 1), (0.665, 0.526, 0.438, 1)),
        )
    ):
        name = f"远景 · 山影 {layer + 1}"
        mat = b.data.materials.new(name)
        mat.use_nodes = True
        mat.diffuse_color = day
        nt = mat.node_tree
        nt.nodes.remove(nt.nodes.get("Principled BSDF"))
        glow = nt.nodes.new("ShaderNodeEmission")
        glow.location = (-193, 178)
        animate(glow.inputs[0], day, evening)
        mat.cycles.emission_sampling = "NONE"
        nt.links.new(glow.outputs[0], nt.nodes.get("Material Output").inputs[0])
        gym.mats[name] = mat
        g = Geo()
        toe, ridge = [], []
        for a in steps(0, TAU, 1920)[:-1]:
            t = a + 0.523 * layer
            bump = (
                0.5 + 0.31 * cos(4 * t) + 0.24 * sin(7 * t + 1.4) + 0.176 * cos(13 * t) + 0.06 * sin(31 * t)
            )
            # The higher shoulder in the east is visible from the west entrance.
            h = (
                0.012
                + 0.011 * layer
                + 0.016 * bump
                + max(0, cos(a - 0.485)) ** 12 * (0.013 + 0.014 * layer)
                + 0.0022 * sin(46 * t)
                + 0.0014 * cos(123 * t)
                + 0.0006 * cos(327 * t)
                + 0.0004 * sin(724 * t)
            )
            r = dist * (1 + 0.058 * cos(7 * t) + 0.032 * sin(11 * t))
            toe.append(polar(a, r, -24))
            ridge.append(polar(a, r, h * dist))
        g.strip(name, [toe, ridge], closed=True, flip=True)
        ob = gym.part("试景 · 大气", name, g, (100, -139, 0))
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        ob.visible_volume_scatter = ob.visible_transmission = False
        ob.hide_select = True
