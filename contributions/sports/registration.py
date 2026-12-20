"""Approximate pinhole fit to the 1700 × 1133 oblique view linked in REFERENCES.md.

22 hand-picked correspondences, square pixels, principal point at image centre.
Pose and focal length were fitted jointly with a soft L1 loss (scale 3 px).
The residual is a consistency check, not surveyed ground accuracy.
"""

from math import dist, sqrt

# Camera coordinates use +X right, +Y down and +Z forward until Blender import.
EYE = (323.39153806, -11.07275169, 144.73119763)
RIGHT = (0.33877808, 0.94086492, -0.00161882)
DOWN = (0.39320300, -0.14314365, -0.90824077)
FWD = (-0.85476360, 0.30705554, -0.41844484)
FOCAL = 1054.19310534
SENSOR_CROP = 1000.0
POINTS = (
    (0, 0, 29.24, 528, 481),
    (77.52, -20.94, 0, 486, 711),
    (77.52, 20.94, 0, 662, 686),
    (61.296, -18.33, 5.435, 489, 656),
    (61.296, 18.33, 5.435, 633, 640),
    (87.12, -72.23, 12.53, 254, 737),
    (95.65, -52.67, 12.53, 328, 749),
    (12.4, -72.23, 12.53, 286, 581),
    (12.4, -46.96, 12.53, 375, 572),
    (-87.12, -72.23, 12.53, 315, 473),
    (-95.65, -52.67, 12.53, 377, 472),
    (-12.4, -72.23, 12.53, 298, 552),
    (-12.4, -46.96, 12.53, 376, 550),
    (87.12, 72.23, 12.53, 846, 626),
    (95.65, 52.67, 12.53, 787, 649),
    (12.4, 72.23, 12.53, 758, 520),
    (12.4, 46.96, 12.53, 693, 531),
    (-87.12, 72.23, 12.53, 694, 438),
    (-95.65, 52.67, 12.53, 645, 447),
    (-12.4, 72.23, 12.53, 752, 499),
    (-12.4, 46.96, 12.53, 682, 505),
    (166, 0.34, 0.1, 619, 919),
)


def residuals():
    for x, y, z, u, v in POINTS:
        point = (x, y, z)

        def depth(axis, point=point):
            return sum(a * (b - c) for a, b, c in zip(axis, point, EYE))

        k = FOCAL / depth(FWD)
        yield dist((u, v), (850 + k * depth(RIGHT), 566.5 + k * depth(DOWN)))


def rms():
    return sqrt(sum(d * d for d in residuals()) / len(POINTS))


def camera(gym, cam):
    """Same perspective. Shift the gate to the frame centre by a sensor crop."""
    from mathutils import Matrix, Vector

    view = cam(gym, "航拍对照", EYE, (40, 90.728, 6), 36 * FOCAL / SENSOR_CROP, -0.022)
    view.data.shift_x = -0.308
    view.rotation_euler = Matrix((Vector(RIGHT), -Vector(DOWN), -Vector(FWD))).transposed().to_euler()
    view.data["reprojection_rms_px"] = rms()


if __name__ == "__main__":
    print(len(POINTS), "landmarks, RMS / max (px)", rms(), max(residuals()))


def verify_camera(scene):
    """Check Blender's sensor fit and projection, including the parent transform."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    view = scene.objects["航拍对照"]
    h = SENSOR_CROP * scene.render.resolution_y / scene.render.resolution_x
    errors = []
    for x, y, z, u, v in POINTS:
        world = view.parent.matrix_world @ Vector((x, y, z))
        p = world_to_camera_view(scene, view, world)
        if p.z <= 0:
            raise ValueError("Landmark behind camera")
        pixel = (
            850 + (p.x - 0.5 + view.data.shift_x) * SENSOR_CROP,
            566.5 + (0.5 - p.y) * h - view.data.shift_y * SENSOR_CROP,
        )
        errors.append(dist(pixel, (u, v)))
    actual = sqrt(sum(e * e for e in errors) / len(errors))
    if abs(actual - rms()) > 0.02:
        raise ValueError(f"Blender camera differs from reference projection: {actual:.4f}")
    print("Sports photo registration: RMS / max (px)", actual, max(errors))
