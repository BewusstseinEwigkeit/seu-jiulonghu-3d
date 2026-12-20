"""Small mesh batches in local metres. Each Site has one rigid campus transform."""

from math import cos, sin, pi
from mathutils import Vector, Matrix

TAU = 2 * pi
Z = Vector((0, 0, 1))
X = Vector((1, 0, 0))
Y = Vector((0, 1, 0))


def steps(lo, hi, count):
    return [lo + (hi - lo) * j / count for j in range(count + 1)]


def polar(a, radius, z):
    return Vector((radius * cos(a), radius * sin(a), z))


def axes(a):
    return Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))


def xy(p, z):
    return p[0], p[1], z


class Geo:
    """Closed prisms, tubes and section sweeps. Sharp edges stay sharp."""

    def __init__(self):
        self.coords = []
        self.faces = []
        self.indices = []
        self.slots = {}
        self.smooth = []

    def verts(self, pts):
        start = len(self.coords)
        self.coords.extend(map(tuple, pts))
        return start

    def face(self, mat, indices, smooth=False):
        self.faces.append(tuple(indices))
        self.indices.append(self.slots.setdefault(mat, len(self.slots)))
        self.smooth.append(smooth)

    def add(self, mat, points, polys, smooth=False):
        off = self.verts(points)
        for face in polys:
            self.face(mat, [off + i for i in face], smooth)

    def quad(self, mat, a, b, c, d):
        i = self.verts((a, b, c, d))
        self.face(mat, (i, i + 1, i + 2, i + 3))

    def join(self, mat, start, end, n, wrap=True, smooth=False):
        for i in range(n if wrap else n - 1):
            j = (i + 1) % n
            self.face(mat, (start + i, start + j, end + j, end + i), smooth)

    def prism(self, mat, points, base, top):
        if top <= base or len(points) < 3:
            raise ValueError((mat, base, top, len(points)))
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        pts = points if area > 0 else points[::-1]
        n = len(pts)
        i = self.verts((p[0], p[1], z) for z in (base, top) for p in pts)
        self.face(mat, range(i + n - 1, i - 1, -1))
        self.face(mat, range(i + n, i + 2 * n))
        self.join(mat, i, i + n, n)

    def cube(self, mat, center, u, v, w):
        """Parallelepiped, full edge vectors in a right-handed basis."""
        c = Vector(center)
        a, b, d = Vector(u) * 0.5, Vector(v) * 0.5, Vector(w) * 0.5
        i = self.verts([q + s for q in (c - d, c + d) for s in (-a - b, a - b, a + b, b - a)])
        self.face(mat, (i + 3, i + 2, i + 1, i))
        self.face(mat, (i + 4, i + 5, i + 6, i + 7))
        self.join(mat, i, i + 4, 4)

    def box(self, mat, x, y, z, w, d, h, yaw=0):
        if min(w, d, h) <= 0:
            raise ValueError((mat, w, d, h))
        u, v = axes(yaw)
        self.cube(mat, (x, y, z), u * w, v * d, Z * h)

    def beam(self, mat, p, q, width, height=None, up=Z):
        p, q = Vector(p), Vector(q)
        u = q - p
        v = up.cross(u)
        if v.length < 1e-6:
            v = X.cross(u)
        v.normalize()
        w = u.normalized().cross(v)
        self.cube(mat, (p + q) * 0.5, u, v * width, w * (height or width))

    def rod(self, mat, p, q, r, n=8, end_r=None, smooth=True):
        p, q = Vector(p), Vector(q)
        u = (q - p).normalized()
        if u.length < 0.99:
            raise ValueError((mat, p, q))
        v = (Z if abs(u.z) < 0.96 else X).cross(u).normalized()
        w = u.cross(v)
        ring = [v * cos(i * TAU / n) + w * sin(i * TAU / n) for i in range(n)]
        j = self.verts(p + t * r for t in ring)
        k = self.verts(q + t * (r if end_r is None else end_r) for t in ring)
        self.face(mat, range(j + n - 1, j - 1, -1))
        self.face(mat, range(k, k + n))
        self.join(mat, j, k, n, smooth=smooth)

    def strip(self, mat, rows, closed=False, smooth=False, flip=False):
        """Connect corresponding samples. A closed strip wraps along each row."""
        prev = None
        for row in rows:
            pts = list(row)
            index = self.verts(pts[::-1] if flip else pts)
            if prev is not None:
                if index - prev != len(pts):
                    raise ValueError("Inconsistent section samples")
                self.join(mat, prev, index, len(pts), closed, smooth)
            prev = index

    def annulus(self, mat, x, y, z, inside, outside, n=64, a=0, b=TAU):
        center = Vector((x, y, z))
        self.strip(
            mat, [(center + polar(t, inside, 0), center + polar(t, outside, 0)) for t in steps(a, b, n)]
        )

    def mesh(self, site, name):
        if not self.coords:
            raise ValueError("Empty mesh: " + name)
        me = site.b.data.meshes.new(name)
        me.from_pydata(self.coords, [], self.faces)
        for key in self.slots:
            me.materials.append(site.mats[key])
        me.polygons.foreach_set("material_index", self.indices)
        me.polygons.foreach_set("use_smooth", self.smooth)
        if me.validate(verbose=True):
            raise ValueError("Blender needed to repair " + name)
        me.update()
        return me


def collection(b, parent, name):
    col = b.data.collections.new(name)
    parent.children.link(col)
    return col


class Site:
    def __init__(self, b, mats, name, pose, parent=None):
        self.b = b
        self.mats = mats
        self.root = collection(b, parent or b.context.scene.collection, name)
        self.bins = {}
        self.anchor = b.data.objects.new(name + " · 定位", None)
        self.root.objects.link(self.anchor)
        self.anchor.location = pose[:3]
        self.anchor.rotation_euler.z = pose[3]
        self.anchor.empty_display_size = 1.5
        self.anchor["campus_xyza"] = list(pose)
        self.matrix = Matrix.Translation(Vector(pose[:3])) @ Matrix.Rotation(pose[3], 4, "Z")

    def group(self, title):
        if title not in self.bins:
            self.bins[title] = collection(self.b, self.root, title)
        return self.bins[title]

    def place(self, folder, name, data, at=(0, 0, 0), yaw=0):
        ob = self.b.data.objects.new(name, data)
        self.group(folder).objects.link(ob)
        ob.parent = self.anchor
        ob.location = at
        ob.rotation_euler.z = yaw
        return ob

    def part(self, folder, name, geo, at=(0, 0, 0), yaw=0):
        return self.place(folder, name, geo.mesh(self, name), at, yaw)
