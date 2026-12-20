"""Selectable shot markers. Linked scene for the vertical print reuses all 3D assets."""
import bpy as b
from pathlib import Path

def prepare(s,options):
    s.name="01  南阶 · 横幅"
    s.render.resolution_x=2400;s.render.resolution_y=1600
    s.cycles.samples=80
    s.render.filepath="//renders/南阶_"
    s.render.use_overwrite=False
    for frame,cam in enumerate(options["portfolio"],1):
        m=s.timeline_markers.new(f"{frame:02d}　{cam}",frame=frame);m.camera=s.objects[cam]
    s.camera=s.objects[options["portfolio"][0]]
    s.frame_set(1)
    s.render.threads_mode="FIXED";s.render.threads=12
    s.cycles.device="GPU"
    p=s.copy();p.use_fake_user=True
    # Copy only the compositor. Render Layers has a scene pointer that a linked copy retains.
    if s.compositing_node_group:
        p.compositing_node_group=s.compositing_node_group.copy()
        p.compositing_node_group.name="建筑摄影 • 竖幅透镜与亮部"
        for node in p.compositing_node_group.nodes:
            if node.type=="R_LAYERS":node.scene=p
    p.name="02  映门 · 竖幅"
    p.render.resolution_x=1680;p.render.resolution_y=2240
    p.timeline_markers.clear()
    p.frame_start=4;p.frame_end=4
    p.camera=p.objects["映门"]
    p.render.filepath="//renders/映门_"
    p.frame_set(4)
    s.frame_set(1)
    # Cameras remain independently adjustable. Save an uncluttered navigation view.
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type!="VIEW_3D":continue
            v=area.spaces.active
            v.overlay.show_overlays=False;v.clip_end=1800
            v.region_3d.view_perspective="CAMERA";v.region_3d.view_camera_zoom=8.0
            v.shading.color_type="MATERIAL"
            v.shading.show_cavity=True
            v.shading.cavity_type="BOTH"
            v.shading.show_shadows=True
    s["如何查看"]="第 1 帧中庭，第 2 帧正阶，第 3 帧仰望，第 4 帧雨读。竖幅请用右上角的场景列表。"
    doc=b.data.texts.new("先读我 · 图书馆南阶")
    doc.write("""东南大学九龙湖校区　李文正图书馆南阶

在右上方场景列表选横幅或竖幅。横幅用左右方向键切换 1 至 4 帧。
第 1 帧  中庭，前场西侧
第 2 帧  正阶，中轴对景
第 3 帧  仰望，三跨雨棚
第 4 帧  雨读，雨后门厅
竖幅      映门，水面低机位

按 F12 渲染当前帧。视口默认使用轻量材质色，方便旋转、修改与检查结构。
所有静帧使用同一组立面、踏步、植被、玻璃和门厅资产。
物体、材质、环境与灯光都可单独编辑，未使用外置运行脚本。
相机参数按实拍拟合，图书馆入口为重点。外围为局部场景的衔接模型。
门厅陈设、夜间照明、植物与路面积水属于场景推定。
照片仅用于测量与参考，金属字由照片轮廓重建，未使用整张建筑照片充当立面。

实景参考
https://seuef.seu.edu.cn/1012/
https://lib.seu.edu.cn/bencandy.php?fid=263&id=631
https://library.seu.edu.cn/_upload/article/images/c3/79/00e737f54eedacb2fc47f6a1e12a/d315b364-20ce-4c15-97d1-713f711caf17.jpg

环境、石材、树木及林下植物来自 Poly Haven 的 CC0 资源。
Granite Tile 03, Concrete Floor 02, Concrete Wall 006, Dirty Concrete
Derelict Airfield 01, Kloppenheim 06, Tree Small 02, Shrub 04
详细来源与技术验收记录随项目附上。
""")
