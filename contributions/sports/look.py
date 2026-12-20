"""Material recipes. Shared node graphs, object-space metres, no facade photographs."""

from pathlib import Path

# Hex colours are sRGB appearance references. Roughness and metalness follow.
FINISH = {
    "zinc": ("钛银铝板", "c3c7ca", 0.34, 0.77),
    "zinc2": ("背阴铝卷", "b7bdc1", 0.37, 0.71),
    "zinc3": ("亮银铝卷", "cdd0d1", 0.33, 0.74),
    "rib": ("双锁边立缝", "969fa7", 0.31, 0.83),
    "sill": ("包边与压条", "9ba4a9", 0.33, 0.74),
    "inner": ("穿孔吸音背板", "878c91", 0.62, 0.2),
    "steel": ("氟碳漆钢梁", "bbbcb4", 0.43, 0.51),
    "gun": ("深灰钢构", "515962", 0.4, 0.65),
    "dark": ("深色胶条", "20272d", 0.63, 0.07),
    "inox": ("拉丝不锈钢", "c5c8c9", 0.25, 0.88),
    "al": ("亚光铝合金", "dcdbd2", 0.29, 0.64),
    "wire": ("钢索", "707278", 0.38, 0.83),
    "glass": ("夹层玻璃", "506e78", 0.098, 0.05),
    "slot": ("采光缝隔热玻璃", "537081", 0.125, 0.16),
    "mglass": ("训练镜 · 银背", "f2f4f2", 0.051, 0.996),
    "ceiltile": ("矿棉吸声板", "cdc7b9", 0.69, 0.04),
    "clear": ("篮板钢化玻璃", "bbdcdf", 0.08, 0.02),
    "clad": ("副馆灰麻石", "999990", 0.65, 0.02),
    "wall": ("浅灰水泥", "b3afa6", 0.75, 0),
    "concrete": ("梁底清水混凝土", "918f89", 0.76, 0),
    "base": ("踢脚深灰花岗石", "686665", 0.63, 0),
    "plaza": ("广场暖白花岗石", "bcb5a7", 0.56, 0),
    "band": ("广场嵌带", "8c8785", 0.55, 0.01),
    "tread": ("荔枝面踏步", "978f87", 0.61, 0),
    "coping": ("磨光压顶", "b8b6b1", 0.45, 0),
    "soffit": ("雨棚铝板", "aaa69b", 0.42, 0.36),
    "roof": ("防水层", "aca69e", 0.69, 0.07),
    "pv": ("光伏晶片", "344563", 0.22, 0.52),
    "bus": ("组件栅线", "8b9ca9", 0.4, 0.6),
    "red": ("广场灯柱 · 朱漆", "76232b", 0.34, 0.28),
    "bronze": ("古铜格栅", "684b39", 0.42, 0.76),
    "reflector": ("灯柱 · 纵向反光板", "c6cbcd", 0.26, 0.45),
    "lamp": ("乳白灯罩", "ffe6bc", 0.32, 0.02),
    "ceiling": ("馆顶照明", "fff5df", 0.25, 0.03),
    "blue": ("注塑看台 · 海蓝", "1643a4", 0.32, 0.03),
    "orange": ("注塑看台 · 橘黄", "f59024", 0.32, 0.03),
    "wood": ("运动枫木地板", "b78b61", 0.277, 0),
    "wood2": ("场边木护墙", "71462f", 0.53, 0),
    "screen": ("屏幕黑场", "12181e", 0.41, 0.14),
    "sand": ("扩散墙 · 暖黄板", "b9a690", 0.53, 0),
    "pitch": ("人工草皮", "527e3d", 0.82, 0),
    "pitch2": ("草皮逆向", "628f49", 0.82, 0),
    "track": ("红色合成跑道", "bf5b40", 0.852, 0),
    "fence": ("包塑绿网", "23594e", 0.49, 0.32),
    "pu": ("训练馆 · 绿硅 PU", "30766a", 0.385, 0.02),
    "rust": ("运动地胶", "ab4f3c", 0.447, 0),
    "ping": ("乒乓台面", "166594", 0.43, 0.08),
    "boot": ("包塑护套", "103f86", 0.46, 0.02),
    "cyan": ("雨棚座椅", "31afce", 0.36, 0.04),
    "relay": ("交接区记号", "487fa9", 0.69, 0.02),
    "chalk": ("球场划线", "f7f5e8", 0.57, 0),
    "foul": ("警示黄", "f6b039", 0.59, 0),
    "hoop": ("橙红篮圈", "d44b25", 0.42, 0.39),
    "grass": ("场边草坪", "69804a", 0.89, 0),
    "road": ("周边沥青", "494a4b", 0.82, 0),
    "leaf0": ("樟绿 · 透叶", "49642b", 0.63, 0),
    "leaf1": ("樟绿 · 鹅黄", "778d3c", 0.65, 0),
    "leaf2": ("樟绿 · 明面", "5c7a34", 0.59, 0),
    "leaf3": ("樟绿 · 深面", "374d23", 0.68, 0),
    "bark": ("行道树皮", "645342", 0.83, 0),
    "soil": ("树池土壤", "514638", 0.89, 0),
}


def rgb(s):
    c = [int(s[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(t / 12.92 if t <= 0.04045 else ((t + 0.055) / 1.055) ** 2.4 for t in c)


def packed(b, path):
    image = b.data.images.load(str(path), check_existing=True)
    image.pack()
    image.filepath = "//CC0/" + path.name
    return image


def animate(socket, v1, v2):
    for i, val in ((1, v1), (2, v2)):
        socket.default_value = val
        socket.keyframe_insert(data_path="default_value", frame=i)


class Palette(dict):
    def __init__(self, b, opts):
        super().__init__()
        self.b = b
        self.path = Path(opts["assets"]) if "assets" in opts else None
        self.textures = {}
        self.old = opts.get("palette", {})
        self.asset = opts["variant"] == "asset"

    def __missing__(self, key):
        if key.startswith("old."):
            name = key[4:]
            color, rough, metal, *_ = self.old[name]
        else:
            name, color, rough, metal = FINISH[key]
        c = rgb(color)
        mat = self.b.data.materials.new("馆 · " + name)
        self[key] = mat
        mat.diffuse_color = (*c, 1)
        mat.use_nodes = True
        nt = mat.node_tree
        bs = nt.nodes.get("Principled BSDF")
        bs.location = (360, 180)
        out = nt.nodes.get("Material Output")
        out.location = (900, 190)
        bs.inputs["Base Color"].default_value = (*c, 1)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal

        def node(kind, x, y):
            n = nt.nodes.new("ShaderNode" + kind)
            n.location = (x, y)
            return n

        def link(src, dst):
            nt.links.new(src, dst)

        def noise(coords, scale, detail, x, y):
            n = node("TexNoise", x, y)
            n.inputs["Scale"].default_value = scale
            n.inputs["Detail"].default_value = detail
            n.inputs["Roughness"].default_value = 0.71
            link(coords, n.inputs["Vector"])
            return n.outputs["Fac"]

        def bump(src, dist, strength=0.36, previous=None):
            n = node("Bump", 84, -510 if previous else -216)
            n.inputs["Strength"].default_value = strength
            n.inputs["Distance"].default_value = dist
            link(src, n.inputs["Height"])
            if previous:
                link(previous, n.inputs["Normal"])
            link(n.outputs["Normal"], bs.inputs["Normal"])
            return n.outputs["Normal"]

        if key.startswith("leaf"):
            scatter = node("BsdfTranslucent", 350, 418)
            scatter.inputs[0].default_value = tuple(v * 1.75 for v in c) + (1,)
            mix = node("MixShader", 632, 314)
            mix.inputs[0].default_value = 0.245
            link(bs.outputs[0], mix.inputs[1])
            link(scatter.outputs[0], mix.inputs[2])
            link(mix.outputs[0], out.inputs[0])
        if key in ("slot", "glass", "clear"):
            # Thin panes transmit shadow rays without caustic paths through every pane.
            bs.inputs["IOR"].default_value = 1.51
            bs.inputs["Coat Weight"].default_value = 0.92
            bs.inputs["Coat Roughness"].default_value = 0.085
            bs.inputs["Metallic"].default_value = 0.78
            clear = node("BsdfTransparent", 366, 438)
            clear.inputs[0].default_value = (0.87, 0.932, 0.956, 1) if key != "clear" else (0.99, 1, 1, 1)
            fres = node("Fresnel", -326, 431)
            k = node("Math", -92, 425)
            k.operation = "MULTIPLY_ADD"
            opacity = {"slot": 0.24, "glass": 0.29, "clear": 0.065}[key]
            k.inputs[1].default_value = 1 - opacity
            k.inputs[2].default_value = opacity
            link(fres.outputs[0], k.inputs[0])
            mix = node("MixShader", 667, 370)
            link(k.outputs[0], mix.inputs[0])
            link(clear.outputs[0], mix.inputs[1])
            link(bs.outputs[0], mix.inputs[2])
            link(mix.outputs[0], out.inputs[0])
            return mat
        if key in ("lamp", "ceiling"):
            bs.inputs["Emission Color"].default_value = (*c, 1)
            if self.asset:
                bs.inputs["Emission Strength"].default_value = 1 if key == "lamp" else 14
            elif key == "lamp":
                animate(bs.inputs["Emission Strength"], 0.3, 12)
            else:
                bs.inputs["Emission Strength"].default_value = 29
        if key in ("pv", "wood", "red", "blue", "orange", "pu", "rust"):
            bs.inputs["Coat Weight"].default_value = 0.54 if key in ("wood", "pu") else 0.37
            bs.inputs["Coat Roughness"].default_value = 0.19
        if key.startswith("old."):
            return mat
        metal_sheet = key in ("zinc", "zinc2", "zinc3", "sill", "inner")
        stone = key in (
            "plaza",
            "tread",
            "band",
            "base",
            "clad",
            "wall",
            "concrete",
            "coping",
            "sand",
            "roof",
        )
        ground = key in ("pitch", "pitch2", "grass", "track", "soil", "road")
        if not (stone or ground or metal_sheet or key in ("wood", "wood2", "pu", "rust", "bark", "chalk")):
            return mat
        pos = node("TexCoord", -1480, 40).outputs["Object"]
        tex = noise(pos, 0.346 if ground else 0.72, 5, -1200, 210)
        if stone and self.path:
            file = {
                "plaza": "granite_tile_03_diff_4k.jpg",
                "tread": "granite_tile_03_diff_4k.jpg",
                "wall": "concrete_wall_006_diff_1k.jpg",
                "clad": "concrete_wall_006_diff_1k.jpg",
                "roof": "dirty_concrete_diff_1k.jpg",
            }.get(key, "concrete_floor_02_diff_1k.jpg")
            if file not in self.textures:
                self.textures[file] = packed(self.b, self.path / file)
            vec = node("VectorMath", -1210, -167)
            vec.operation = "SCALE"
            vec.inputs["Scale"].default_value = 0.187 if key == "plaza" else 0.275
            link(pos, vec.inputs[0])
            im = node("TexImage", -951, -142)
            im.projection = "BOX"
            im.projection_blend = 0.19
            im.image = self.textures[file]
            link(vec.outputs[0], im.inputs[0])
            stain = node("MixRGB", -632, 72)
            stain.inputs[0].default_value = 0.41
            link(tex, stain.inputs[1])
            link(im.outputs[0], stain.inputs[2])
            tex = stain.outputs[0]
        grain = pos
        if key in ("wood", "wood2", "bark", "pitch", "pitch2") or metal_sheet:
            direction = node("VectorMath", -1129, -382)
            direction.operation = "MULTIPLY"
            direction.inputs[1].default_value = {
                "wood": (0.17, 6.4, 0.9),
                "wood2": (2.31, 2.31, 0.093),
                "bark": (2.61, 2.61, 0.33),
                "pitch": (1.0, 0.337, 1.0),
                "pitch2": (1.0, 0.337, 1.0),
            }.get(key, (1.0, 1.0, 0.18))
            link(pos, direction.inputs[0])
            grain = direction.outputs[0]
        scale = (
            26
            if metal_sheet
            else {"track": 271, "bark": 12, "wood2": 43, "grass": 41, "pitch": 102, "pitch2": 102}.get(
                key, 134
            )
        )
        detail = noise(grain, scale, 3, -627, -379)
        color = node("ValToRGB", -342, 300)
        width = {
            "track": 0.257,
            "pitch": 0.297,
            "pitch2": 0.289,
            "grass": 0.559,
            "bark": 0.63,
            "chalk": 0.105,
            "wood": 0.136,
            "pu": 0.07,
            "rust": 0.069,
            "tread": 0.54,
            "plaza": 0.41,
        }.get(key, 0.093 if metal_sheet else 0.345)
        ramp = color.color_ramp
        for k, e in enumerate(ramp.elements):
            e.position = 0.14 if k == 0 else 0.817
            e.color = tuple(t * (1 + width * (2 * k - 1)) for t in c) + (1,)
        link(tex, color.inputs["Fac"])
        link(color.outputs[0], bs.inputs["Base Color"])
        r = node("MapRange", -311, -104)
        for i, v in enumerate((0.15, 0.78, rough - 0.105, min(1, rough + 0.093)), 1):
            r.inputs[i].default_value = v
        link(tex, r.inputs[0])
        link(r.outputs[0], bs.inputs["Roughness"])
        if ground or key in ("wood", "wood2", "bark", "chalk"):
            flecks = node("MixRGB", 70, 445)
            flecks.blend_type = "MULTIPLY"
            flecks.inputs[0].default_value = 0.39 if ground else 0.22
            link(color.outputs[0], flecks.inputs[1])
            link(detail, flecks.inputs[2])
            link(flecks.outputs[0], bs.inputs["Base Color"])
        normal = bump(
            detail,
            0.00024 if metal_sheet else (0.0072 if ground else 0.0017),
            0.21 if metal_sheet else (0.25 if key == "wood" else 0.47),
        )
        if key in ("track", "pitch", "pitch2", "grass", "bark", "wood2", "chalk"):
            # Two scales survive the change in pixel footprint from track level
            # to the high aerial view. Coarser variation represents patches of
            # wear rather than literal grains the size of a concrete aggregate.
            size, strength = {
                "track": (38.0, 0.57),
                "pitch": (18.7, 0.46),
                "pitch2": (18.7, 0.46),
                "grass": (11.2, 0.51),
                "bark": (6.1, 0.51),
                "wood2": (13.0, 0.29),
                "chalk": (108.0, 0.12),
            }[key]
            medium = noise(grain, size, 4, -905, -747)
            texture = node("ValToRGB", -618, -752)
            low, high = texture.color_ramp.elements
            low.position, high.position = 0.348, 0.653
            low.color, high.color = (0.195, 0.163, 0.129, 1), (1.574, 1.57, 1.49, 1)
            link(medium, texture.inputs[0])
            blend = node("MixRGB", 101, 747)
            blend.blend_type = "MULTIPLY"
            blend.inputs[0].default_value = strength
            link(flecks.outputs[0], blend.inputs[1])
            link(texture.outputs[0], blend.inputs[2])
            link(blend.outputs[0], bs.inputs["Base Color"])
            bump(medium, 0.0016 if key in ("track", "chalk", "wood2") else 0.011, 0.457, normal)
            if key in ("pitch", "pitch2", "grass"):
                bs.inputs["Sheen Weight"].default_value = 0.12
                bs.inputs["Sheen Tint"].default_value = (0.544, 0.715, 0.325, 1)
        if key in ("plaza", "band", "wood", "roof"):
            brick = node("TexBrick", -935, -674)
            brick.offset = 0.5 if key == "wood" else 0
            brick.offset_frequency = 2
            width, height = {"wood": (1.51, 0.112), "roof": (2.4, 2.4)}.get(key, (1.2, 0.6))
            for param, value in (
                ("Scale", 1),
                ("Brick Width", width),
                ("Row Height", height),
                ("Mortar Size", 0.0013 if key == "wood" else 0.0045),
                ("Mortar Smooth", 0.18),
            ):
                brick.inputs[param].default_value = value
            link(pos, brick.inputs[0])
            brick.inputs[1].default_value = (1.0, 1.0, 0.983, 1.0)
            brick.inputs[2].default_value = (
                (0.685, 0.626, 0.552, 1.0) if key == "wood" else (0.829, 0.829, 0.82, 1.0)
            )
            brick.inputs[3].default_value = (0.28, 0.265, 0.241, 1.0)
            joint = node("MixRGB", 203, 312)
            joint.blend_type = "MULTIPLY"
            joint.inputs[0].default_value = 0.95
            link(brick.outputs[0], joint.inputs[2])
            link(flecks.outputs[0] if key == "wood" else color.outputs[0], joint.inputs[1])
            link(joint.outputs[0], bs.inputs["Base Color"])
            fine = node("Math", -305, -658)
            fine.operation = "SUBTRACT"
            fine.inputs[0].default_value = 1
            link(brick.outputs["Fac"], fine.inputs[1])
            bump(fine.outputs[0], 0.001 if key == "wood" else 0.006, 0.58, normal)
        return mat
