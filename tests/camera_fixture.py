"""Two scenes, shared geometry. A requested camera must win over a timeline binding."""
from pathlib import Path
import runpy
def build(b,options):
    from mathutils import Vector
    runpy.run_path(str(Path(__file__).resolve().parents[1]/"modules"/"sample.py"))["build"](b,{})
    s=b.context.scene
    other=s.camera.copy()
    other.animation_data_clear()
    other.name="上方"
    s.collection.objects.link(other)
    other.location=(-5,1.5,13)
    other.rotation_euler=(Vector((0,0,.8))-other.location).to_track_quat("-Z","Y").to_euler()
    s.timeline_markers.new("原机位",frame=1).camera=s.camera
    p=s.copy()
    p.use_fake_user=True
    p.timeline_markers.clear()
    p.name="另一视图"
    p.camera=other
    s.frame_set(1)
