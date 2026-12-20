"""Solely a negative test. The checker must block publication and preserve the valid build."""
def build(b,options):
    b.ops.mesh.primitive_plane_add(size=2)
    obj=b.context.object
    obj.modifiers.new("高细分","SUBSURF").render_levels=4
    obj.modifiers.new("未烘焙衣料","CLOTH")
    missing=b.data.images.new("失效外链",width=64,height=64)
    missing.source="FILE";missing.filepath="//no_such_asset_1902.png";missing.use_fake_user=True
    texture=b.data.images.new("尺寸检查",width=512,height=256)
    texture.use_fake_user=True
    texture.pack()
