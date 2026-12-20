"""Physical sun direction, photographic exposure and a calibrated camera rig."""
import bpy as b
from .kit import *
from math import radians
def sky(folder,options):
    s=b.context.scene
    w=s.world=D.worlds.new("室外自然光 • 实测全天空")
    w.use_nodes=True
    nt=w.node_tree;nodes=nt.nodes
    sky=nodes.new("ShaderNodeTexEnvironment")
    file=options.get("sky","green_point_park_2k.hdr")
    im=D.images.load(str(folder/file));im.pack();im.filepath="//assets/"+file
    sky.image=im;sky.interpolation="Linear"
    tc=nodes.new("ShaderNodeTexCoord");tc.location=(-1070,230)
    mapping=nodes.new("ShaderNodeMapping");mapping.location=(-863,230)
    mapping.inputs["Rotation"].default_value=(0,0,radians(options.get("turn",108)))
    sky.location=(-565,230)
    nt.links.new(tc.outputs["Generated"],mapping.inputs[0]);nt.links.new(mapping.outputs[0],sky.inputs[0])
    bg=nodes.get("Background");nt.links.new(sky.outputs["Color"],bg.inputs[0])
    bg.inputs[1].default_value=options.get("strength",1.15)
    s.view_settings.view_transform="AgX"
    s.view_settings.look=options.get("look","AgX - Medium High Contrast")
    s.view_settings.exposure=options.get("ev",.28)
    s.render.engine="CYCLES";s.render.film_transparent=False
    s.cycles.samples=64;s.cycles.use_denoising=True
    s.cycles.max_bounces=9;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=4
    s.cycles.transmission_bounces=8;s.cycles.transparent_max_bounces=12
    s.cycles.blur_glossy=.28;s.cycles.sample_clamp_indirect=8
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.resolution_x=1920;s.render.resolution_y=1280;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.render.image_settings.color_depth="8"
    s.render.fps=24;s.frame_start=1;s.frame_end=1
    s.cycles.seed=1902;s.cycles.use_adaptive_sampling=False
def cams(options):
    s=b.context.scene;group("90 摄影机")
    def cam(name,pos,focus,lens,shift=0,ap=8):
        if options.get("keep") and name not in options["keep"]:return None
        me=D.cameras.new(name)
        me.type="PERSP";me.sensor_width=36;me.sensor_fit="HORIZONTAL"
        me.lens=lens;me.shift_y=shift;me.clip_start=.065;me.clip_end=1500
        me.dof.use_dof=True;me.dof.aperture_fstop=ap;me.dof.aperture_blades=9
        me.dof.focus_distance=(Vector(focus)-Vector(pos)).length
        me.passepartout_alpha=.96
        return instance(name,me,pos,rot=(Vector(focus)-Vector(pos)).to_track_quat("-Z","Y"))
    main=cam("正阶",(0,-35.8,-3.656),(0,0,5.194),23.0)
    cam("仰望",(0,-16.74,.178),(0,0,8.74),16.32)
    cam("近门",(-2.15,-12.38,0.38),(.31,2.4,4.56),26,.089)
    cam("东阶",(9.83,-22.6,-2.12),(-1.25,-.2,5.15),24.5,.045)
    cam("西廊",(-18.5,-18.6,-1.55),(-2.,-.5,6.65),25.5,.03)
    cam("题字",(-5.6,-4.85,1.54),(.05,2.45,6.73),42,.012,5.6)
    cam("雨棚",(-10.25,-8.42,1.42),(1.95,2.8,5.83),21,.038)
    cam("立面",(0,-46.72,-3.69),(0,0,2.98),32.7,.093)
    cam("扶手",(10.27,-27.96,-3.56),(3.4,-2.3,4.28),30,.01,3.8)
    cam("拾级",(5.4,-19.752,-1.61),(.16,.0,4.83),22.4,.049)
    cam("斜阳",(-6.68,-16.214,-.894),(.22,.73,5.68),20.68,.04)
    cam("门楣",(-4.846,-12.051,.142),(.21,.68,4.42),19.74,.03)
    cam("迎面",(0,-25.742,-2.746),(0,-.1,6.08),21.32,.028)
    cam("雨声",(4.15,-6.04,1.227),(-.33,3.121,4.565),23.8,.018)
    cam("林下",(-25.1,-16.6,-3.59),(-3.53,1.83,7.62),49,.02,3.2)
    cam("东望",(24.07,-18.72,-3.83),(.84,.85,7.63),50,0,3.2)
    cam("树下",(-19.5,-25.32,-3.71),(-.17,.11,7.43),38,.04,4)
    cam("叶隙",(19.9,-26.617,-3.68),(.15,.05,7.12),45,.017,3.1)
    cam("留影",(0,-19.913,-1.41),(0,-.1,6.18),18.228,.0,8)
    cam("玉阶",(9.85,-21.41,-2.54),(-1.8,.23,4.976),29.2,.017,5.6)
    cam("前场西",(-21.7,-45,-3.89),(-1.2,0,6.37),45,.0,5.1)
    cam("前场东",(22.25,-45.81,-3.92),(.18,-.9,6.12),47.2,.02,4.2)
    cam("台旁",(-14.15,-31.635,-3.936),(-1.21,1.68,6.0),35.23,.015,4.21)
    cam("梧荫",(14.72,-31.57,-3.954),(1.56,.62,6.43),34,.02,3.8)
    cam("侧方",(-21.74,-33.0,-3.68),(-.12,.04,6.36),52,.02,4.5)
    cam("书声",(17.9,-31.61,-3.78),(0.23,.667,6.431),54,.018,3.2)
    cam("朝晖",(-18.669,-37.751,-3.96),(-.813,1.311,6.56),44.5,.024,4)
    cam("阅尽",(19.783,-39.225,-3.79),(.258,1.,6.412),43.24,.021,4)
    cam("春庭",(-22.69,-43.268,-3.72),(-1.16,.139,6.212),50,.038,3.3)
    cam("长阶",(0,-34.214,-3.893),(0,.385,5.891),20.52,.008,7.)
    cam("中庭",(-22.416,-44.46,-3.815),(-.348,.325,5.59),44.69,.007,4.5)
    cam("秋水",(-23.785,-45.684,-3.501),(-.229,.479,4.69),48.22,.029,3.3)
    cam("入馆",(0,-18.95,-1.788),(0,0,7.219),17.664,.011,8.)
    cam("阶前雨",(-3.03,-23.963,-3.878),(-.67,-.1,5.44),19.76,.002,6.)
    cam("晚归",(.41,-15.811,-1.788),(.11,1.18,5.27),17,.0,5.6)
    cam("雨霁",(-1.4,-33.865,-4.999),(.29,-.43,5.3),21.4,.017,6.4)
    cam("檐下",(-6.352,-7.23,.542),(.55,3.01,3.774),20.21,.024,4.2)
    cam("清夜",(0,-8.043,.486),(0,1.46,2.296),17.78,.057,6.)
    cam("雨读",(5.631,-8.115,.407),(-.38,2.76,2.674),21.63,.038,6.3)
    cam("门灯",(-3.311,-7.86,.381),(.09,2.53,2.827),18.1,.011,5.8)
    cam("灯色",(-8.353,-8.09,.629),(.363,1.833,3.007),22.35,.02,5.3)
    cam("映门",(0,-8.17,.578),(0,2.01,.47),21.3,.015,10.)
    cam("夏雨",(-3.13,-8.083,.674),(.067,1.67,.488),22.66,.027,9.4)
    cam("冬夜",(4.39,-8.152,.413),(.11,2.,.952),23.3,-.021,8.6)
    cam("雨榭",(2.4,-8.18,.279),(.11,1.65,1.782),15.27,.023,8.0)
    cam("浅水",(-.135,-8.195,.422),(.214,2.706,.704),19.3,.014,9.7)
    cam("余照",(2.441,-8.111,.41),(.184,2.731,.668),20.37,.011,7.1)
    s.camera=s.objects.get(options.get("main","正阶")) or main
    if not s.camera:raise ValueError("未保留第一机位")
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type=="VIEW_3D":
            v=area.spaces.active
            v.region_3d.view_perspective="CAMERA";v.overlay.show_overlays=False
            v.shading.color_type="MATERIAL";v.shading.show_cavity=True
            v.clip_end=2000
