"""A tiny, repeatable lighting and instancing benchmark. No external data."""
from math import sin,cos,pi
def build(b,options):
    from mathutils import Vector
    S=b.context.scene;D=b.data
    S.name="实例与光照测试";S.render.engine="CYCLES";S.cycles.samples=12;S.cycles.use_denoising=True
    S.render.resolution_x=800;S.render.resolution_y=450;S.render.resolution_percentage=100
    S.frame_start=1;S.frame_end=4;S.render.fps=24
    S.world=D.worlds.new("柔光");S.world.use_nodes=True
    bg=S.world.node_tree.nodes["Background"];bg.inputs[0].default_value=(.28,.35,.48,1);bg.inputs[1].default_value=.46
    S.view_settings.view_transform="AgX";S.view_settings.look="AgX - Medium High Contrast"
    def material(name,color,metal=0):
        mat=D.materials.new(name);mat.use_nodes=True;mat.diffuse_color=(*color,1)
        bs=mat.node_tree.nodes["Principled BSDF"];bs.inputs["Base Color"].default_value=(*color,1)
        bs.inputs["Metallic"].default_value=metal;bs.inputs["Roughness"].default_value=.29
        return mat
    surface=material("样片共用釉面",(.2,.47,.55),.22)
    nt=surface.node_tree
    info=nt.nodes.new("ShaderNodeObjectInfo");info.location=(-510,300)
    nt.links.new(info.outputs["Color"],nt.nodes["Principled BSDF"].inputs["Base Color"])
    floor=material("深灰底板",(.032,.045,.062))
    b.ops.mesh.primitive_plane_add(size=260,location=(0,0,-.01))
    b.context.object.data.materials.append(floor)
    b.ops.mesh.primitive_cube_add(size=1)
    tile=b.context.object;tile.name="基准单元";tile.data.name="倒角单元"
    bevel=tile.modifiers.new("一次成型","BEVEL");bevel.width=.071;bevel.segments=5
    b.ops.object.modifier_apply(modifier=bevel.name)
    tile.data.materials.append(surface)
    for j in range(12):
        for i in range(16):
            ob=tile if i+j==0 else tile.copy()
            if i+j:
                if options.get("unique"):ob.data=tile.data.copy()
                S.collection.objects.link(ob)
            x,y=(i-7.5)*.54,(j-5.5)*.54
            k=.5+.5*sin(.96*x+1.44*y-.61*cos(x))
            v=.5+.5*cos(y*1.42-.82*x)
            h=.38+1.08*k+.67*v
            ob.scale=(.495,.495,h);ob.location=(x,y,h/2)
            ob.color=(.044+.22*k,.207+.45*v,.26+.25*v,1) if k<.91 else (.96,.405,.078,1)
    for loc,power,size,color in [((-3,-4,9),1160,6,(1,.83,.66)),((3,6,6),1020,5,(.54,.8,1))]:
        lt=D.lights.new("试光","AREA");lt.energy=power;lt.shape="DISK";lt.size=size;lt.color=color
        o=D.objects.new(lt.name,lt);S.collection.objects.link(o);o.location=loc
        o.rotation_euler=(Vector((0,0,.4))-o.location).to_track_quat("-Z","Y").to_euler()
    cam=D.cameras.new("测试机位");cam.type="ORTHO";cam.ortho_scale=13.9
    o=D.objects.new("试拍",cam);S.collection.objects.link(o);S.camera=o
    for f in [1,4]:
        o.location=(6+.32*(f-1),-11,9.5)
        o.rotation_euler=(Vector((0,0,.86))-o.location).to_track_quat("-Z","Y").to_euler()
        o.keyframe_insert(data_path="location",frame=f);o.keyframe_insert(data_path="rotation_euler",frame=f)
    S.frame_set(1)
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type=="VIEW_3D":
            view=area.spaces.active;view.region_3d.view_perspective="CAMERA";view.shading.color_type="OBJECT";view.overlay.show_overlays=False

    # Compact test library for the independent link/partition test.
    block=D.collections.new("试验单元")
    S.collection.children.link(block)
    for ob in list(S.collection.objects):
        block.objects.link(ob)
        S.collection.objects.unlink(ob)
