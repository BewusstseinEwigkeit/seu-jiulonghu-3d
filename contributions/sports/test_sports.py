"""Numerical checks against campus ways. No Blender, network or local images needed."""

import json
import math
import unittest
from shapely.geometry import LineString, Polygon, box

import course
import project
import registration


def local(p, pose):
    x, y, _, yaw = pose
    s, c = math.sin(yaw), math.cos(yaw)
    return (p[0] - x) * c + (p[1] - y) * s, (p[1] - y) * c - (p[0] - x) * s


class CampusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ways = project.survey()

    def test_eight_control_points(self):
        # Four outer corners and four stair toes in the original way.
        pts = [local(p, project.GYM_POSE) for p in self.ways[project.GYM][-1]]
        d2 = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for x, y in ((87.0, 72.0), (77.5, 21.0)):
                    d2.append(min(math.dist(p, (sx * x, sy * y)) ** 2 for p in pts))
        self.assertLess(math.sqrt(sum(d2) / 8), 1.37)

    def test_neighbours(self):
        hall = Polygon(self.ways[project.GYM][-1])
        for key, dist in (("851764288", 38.409), ("300020024", 64.738)):
            self.assertAlmostEqual(hall.distance(Polygon(self.ways[key][-1])), dist, delta=0.002)

    def test_fit_osm_line_not_outer_lane(self):
        pts = self.ways[project.TRACK][-1][:-1]
        line = LineString([(0, -42.049), (0, 42.049)])
        from shapely.geometry import Point

        e2 = [(line.distance(Point(local(p, project.FIELD_POSE))) - 42.054) ** 2 for p in pts]
        self.assertLess(math.sqrt(sum(e2) / len(pts)), 0.677)
        centre = Polygon(self.ways[project.PITCH][-1]).centroid
        self.assertLess(math.hypot(*local((centre.x, centre.y), project.FIELD_POSE)), 3.42)

    def test_oblique_projection(self):
        self.assertEqual(len(registration.POINTS), 22)
        self.assertLess(registration.rms(), 9.13)
        self.assertLess(max(registration.residuals()), 21.4)

    def test_manifest(self):
        doc = json.loads((project.HERE / "assembly.json").read_text("utf8"))
        entries = doc["parts"]
        self.assertCountEqual([e["collection"] for e in entries], [project.HALL, project.FIELD, project.OPT])
        for entry in entries:
            self.assertEqual((project.HERE / entry["file"]).resolve(), project.OUT / "asset.blend")


class CourseTests(unittest.TestCase):
    def test_closed_lanes_and_starts(self):
        self.assertEqual(course.N, len(course.STAGGER_400))
        for i, stagger in enumerate(course.STAGGER_400):
            with self.subTest(lane=i + 1):
                length = course.lap(i)
                count = 12000
                p = [course.point(i, j * length / count)[:2] for j in range(count + 1)]
                self.assertLess(math.dist(p[0], p[-1]), 1.0e-9)
                measured = math.fsum(math.dist(a, b) for a, b in zip(p, p[1:]))
                self.assertAlmostEqual(measured, length, delta=0.00004)
                self.assertAlmostEqual(measured - stagger, 400, delta=0.0013)
                self.assertAlmostEqual(measured - (length + stagger) / 2, 200, delta=0.0007)

    def test_straights_and_transitions(self):
        for i in range(course.N):
            radius = course.measuring_radius(i)
            bend = math.pi * radius
            straight = 2 * course.HALF
            for s, x, y in (
                (0, -radius, -course.HALF),
                (bend, radius, -course.HALF),
                (bend + straight, radius, course.HALF),
                (2 * bend + straight, -radius, course.HALF),
            ):
                pt = course.point(i, s)[:2]
                self.assertLess(math.dist(pt, (x, y)), 1.0e-8)
                before = course.point(i, s - 1.0e-4)
                after = course.point(i, s + 1.0e-4)
                self.assertAlmostEqual(math.dist(before[:2], after[:2]), 0.0002, places=8)
            self.assertLess(math.dist(course.point(i, -75)[:2], (-radius, -course.HALF + 75)), 1.0e-8)

    def test_edges_and_pitch(self):
        line = LineString([(0, -course.HALF), (0, course.HALF)])
        inner = line.buffer(course.R - 0.32, quad_segs=96)
        pitch = box(-34.0, -52.5, 34.0, 52.5)
        self.assertTrue(inner.contains(pitch))
        self.assertGreater(pitch.distance(inner.exterior), 0.6)
        rubber, footprint = (Polygon(course.perimeter(m)) for m in (0.191, 0.41))
        self.assertTrue(rubber.is_valid and footprint.is_valid)
        self.assertTrue(footprint.contains(rubber))
        self.assertTrue(rubber.contains(line.buffer(course.OUT, quad_segs=96)))
        self.assertTrue(rubber.contains(box(-course.OUT, -59.0, -course.R, 71.0)))
        self.assertTrue(
            box(-course.FENCE_X, -course.FENCE_Y, course.FENCE_X, course.FENCE_Y).contains(footprint)
        )


if __name__ == "__main__":
    unittest.main()
