"""A lightweight, non-destructive Blender compositor, in scene-linear space."""
import bpy as b
def setup(options):
    s=b.context.scene
    s.render.dither_intensity=2.35
    s.cycles.filter_width=options.get('filter_width',1.37)
    s.view_settings.use_white_balance=True
    s.view_settings.white_balance_temperature=options.get("wb",6840)
    s.view_settings.white_balance_tint=options.get("tint",1.6)
    s.render.use_compositing=True
    s.render.compositor_device="CPU"
    g=b.data.node_groups.new("建筑摄影 • 透镜与亮部","CompositorNodeTree")
    g.interface.new_socket(name="Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    s.compositing_node_group=g
    def compositor(typ,x,label):
        n=g.nodes.new(typ);n.location=(x,150);n.label=label;n.width=220
        return n
    inp=compositor("CompositorNodeRLayers",-650,"线性原片")
    soft=compositor("CompositorNodeGlare",-340,"高光扩散")
    soft.inputs["Type"].default_value="Bloom"
    soft.inputs["Threshold"].default_value=1.45
    soft.inputs["Strength"].default_value=options.get('bloom',.089)
    soft.inputs["Size"].default_value=.366
    soft.inputs["Clamp"].default_value=True
    soft.inputs["Maximum"].default_value=7
    lens=compositor("CompositorNodeLensdist",-35,"镜片微畸变")
    lens.inputs["Distortion"].default_value=options.get("distortion",.006)
    lens.inputs["Dispersion"].default_value=options.get('dispersion',.0016)
    lens.inputs["Fit"].default_value=True
    out=compositor("NodeGroupOutput",267,"相机输出")
    g.links.new(inp.outputs["Image"],soft.inputs["Image"])
    g.links.new(soft.outputs["Image"],lens.inputs["Image"])
    g.links.new(lens.outputs[0],out.inputs[0])
