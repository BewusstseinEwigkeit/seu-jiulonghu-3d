"""Pack botanical meshes, signage and actual emissive luminaires for Cycles."""
from pathlib import Path

def pictures(b,m,k,opt,used):
    # Input atlas uses straight alpha. Its transparent borders were colour-dilated at bake time.
    if opt.get('signs'):
        add_atlas(b,k,m,Path(opt['signs']),'wayfinding','全馆导视',.267)
    art=Path(__file__).resolve().parents[2]/'assets'
    if 'projected' in used:add_atlas(b,k,m,art/'讲堂投影.webp','projected','润良报告厅 · 馆舍放映',.681)
    if 'leaves' in used:add_atlas(b,k,m,art/'水墨册页.png','leaves','水墨册页 · 纸本（创作）',.011)
    if 'stationery' in used:add_atlas(b,k,m,art/'文房器物.png','stationery','装帧与纸本（创作）',.002)
    if 'porcelain' in used:add_atlas(b,k,m,art/'文房器物.png','porcelain','青花 · 釉下山水（创作）',0.)
    if 'figures' in used:add_atlas(b,k,m,art/'人物四景.png','figures','纸本 · 人物四景（创作）',0.)
    if 'album' in used:add_atlas(b,k,m,art/'书画小品.png','album','双排书画 · 陈列小品（创作）',.014)
    if 'inkpaper' in used:add_atlas(b,k,m,art/'江南六景.png','inkpaper','纸本 · 江南六景（创作）',.036)
    if 'memory' in used:add_atlas(b,k,m,art/'学习书房展板.png','memory','学习书房 · 年代展板',.016)
    if used & {'print','coffer','fresco'}:add_atlas(b,k,m,art/'丝路壁画.png','fresco','丝路 · 彩色印刷',.012)
    if 'scroll' in used:add_atlas(b,k,m,art/'丝路长卷.png','scroll','丝路 · 展厅长卷',.017)
    if 'fresco' in k.M:k.M['coffer']=k.M['print']=k.M['fresco']
def add_atlas(b,k,m,path,key,name,emit):
    sh=m.shade(name,key,(.14,.24,.047),.62)
    if key=='porcelain':
        m.feed(sh.inputs['Coat Weight'],.782)
        m.feed(sh.inputs['Coat Roughness'],.073)
        m.feed(sh.inputs['Roughness'],.179)
        m.feed(sh.inputs['IOR'],1.518)
        m.bump(m.noise(m.node('TexCoord').outputs['Object'],374.,2),.000074,.233)
    im=k.D.images.load(str(path),check_existing=True);im.pack();im.filepath='//assets/'+path.name
    coord=m.node('TexCoord');tex=m.node('TexImage',image=im)
    m.feed(tex.inputs['Vector'],coord.outputs['UV'])
    alpha=tex.outputs['Alpha'];c=tex.outputs['Color'];m.feed(sh.inputs[0],c)
    if key in ('album','leaves','inkpaper','figures'):
        from .finishes import xuan
        xuan(m,sh,c,coord.outputs['Object'])
        emit=0
    m.feed(sh.inputs["Emission Color"],c);m.feed(sh.inputs["Emission Strength"],emit);shade=sh.outputs[0]
    clear=m.node('BsdfTransparent');combine=m.node('MixShader')
    m.feed(combine.inputs[0],alpha);m.feed(combine.inputs[1],clear.outputs[0]);m.feed(combine.inputs[2],shade)
    m.feed(m.out.inputs[0],combine.outputs[0]);m.layout()
def botany(b,k,m,opt,data):
    root=Path(opt['garden'])
    scans={n:a['scan'] for n,a in data['lib'].items() if 'scan' in a}
    used={p[0] for g in [*data['groups'].values(),*data['lib'].values()] for p in g['surface']}
    pictures(b,m,k,opt,used)
    if not scans:return {}
    ids=sorted(set(scans.values()))
    with b.data.libraries.load(str(root/'植物源.blend'),link=False,relative=True) as (src,dst):
        missing=set(ids)-set(src.objects)
        if missing:raise ValueError('缺植物母版 '+str(missing))
        dst.objects=list(ids)
    meshes={name:dst.objects[ids.index(key)].data for name,key in scans.items()}
    for db in list(b.data.user_map()):
        if db.library_weak_reference and not db.library and not isinstance(db,b.types.Object):
            db.user_remap(db.copy())
    for n,s in scans.items():meshes[n]=dst.objects[ids.index(s)].data
    return meshes
def studio_lights(k,sc,options,spots):
    from mathutils import Vector
    import bpy as b
    k.group("91 公共照明/采光井与阅读区")
    def panel(x,y,z,w,d,p,col=(1.,.858,.746),gloss=False):
        lt=b.data.lights.new("反射灯盘","AREA");lt.energy=p;lt.color=col
        lt.shape="RECTANGLE";lt.size=w;lt.size_y=d
        if abs(w-d)<.0001 and w<.152:lt.shape='DISK'
        ob=k.instance("漫射照明",lt,(x,y,z));ob.visible_camera=False;ob.visible_glossy=gloss;ob.visible_transmission=False
    zlist=(-5.56,0.,4.91,9.90,14.88,19.85)
    for j,z in enumerate(zlist[:-1]):
        ceil=zlist[j+1]-.65
        for y in (15.8,80.8):
            for x in (-49,-28,28,49):
                if j==1 and x==-28 and y<30:continue
                panel(x,y,ceil,18.6,15.4,2820.)
        for x in (-53,53):
            for y in (35.,60.):panel(x,y,ceil,12.,19.,2530.)
        for x in (-9.56,9.56):
            for y in (31.1,48.26,65.16):panel(x,y,ceil,5,14.,642.)
        for y in [18.1,82.1]:
            if y<30 and j==1:continue
            panel(0,y,ceil,11.483,10.18,1258.)
        if j<=3:
            for x in (-78,78):
                for y in (40.,56.):
                    if x<0 and j==1 and y<48 or x>0 and j in [2,3]:continue
                    if x<0 and j==2:continue
                    panel(x,y,ceil,22.,11.6,2544.)
        if j==0:
            for y in (8.,31.,49.,66.,90.):panel(0,y,ceil,10.,13.,1346.)
    panel(-76.,42.546,8.906,21.365,19.387,3571.,(.939,.962,1.))
    panel(-91.531,54.672,8.081,5.509,7.371,97.,(.744,.839,1.))
    panel(-81.516,60.503,8.347,9.339,6.213,418.,(.96,.97,1.))
    for x in [-74.566,-70.769,-66.972]:panel(x,60.07,7.96,3.451,5.609,161.)
    panel(69.854,48.276,12.879,4.217,12.531,2628.,(1.,.726,.467))
    panel(79.416,48.276,13.781,12.611,21.447,2691.,(1.,.862,.76))
    panel(89.562,48.276,9.313,4.72,18.602,695.)
    panel(89.562,48.276,13.75,4.72,18.602,845.)
    panel(0,7.481,8.123,19.,6.6,1860.)
    panel(0,16.894,3.55,10.4,6.6,744.)
    panel(0,11.783,3.595,31.648,1.95,1152.)
    panel(-30.997,21.636,3.231,26.584,3.105,231.,(1.,.932,.89))
    panel(0.,58.496,8.661,12.512,17.452,1469.,(.968,.988,1.))
    panel(-28.403,42.935,19.707,27.031,32.175,14257.,(.881,.947,1.))
    panel(0,65.978,8.477,11.259,2.154,425.,(1.,.89,.761))
    for y in (42.218,47.194,52.466):panel(68.204,y,3.161,1.521,4.568,161.,(1.,.927,.863))
    # The physical emitter is visible through the optic. A second, displaced
    # photometric disk would produce a second bright dot in every shiny surface.
    for x in [23.73,27.37,30.47,34.237]:
        for u in (-1,1):panel(x,16.784+u*.378,18.251,.055,.055,3.117 if x==30.47 else 4.192,(1.,.831,.611))
    for x in [22.851,25.829,28.844,31.839,34.851]:
        for u in [-1,1]:
            if x==28.844 and u<0:continue
            panel(x,16.776+u*1.41,18.185,.084,.084,6.54 if u==1 else 4.92,(1.,.879,.751))
    for u in [-1,1]:
        panel(28.351,16.777+u*1.343,18.015,13.823,1.28,37.27 if u==1 else 32.35,(1.,.921,.864))
        # Four linear sources, each inside its own aluminium extrusion.
        # The gap at a mullion should not itself emit light.
        for j in range(4):
            panel(24.054+j*2.572,16.777+u*.143,15.997,2.421,.048,
                  (5.752,5.931,5.618,5.885)[j],(1.,.884,.738))
    panel(40.342,17.894,18.429,6.65,5.175,97.64,(1.,.902,.779))
    panel(39.59,18.13,18.377,1.168,3.352,81.421,(1.,.861,.734),True)
    panel(42.896,18.603,18.319,.73,7.913,66.738,(1.,.851,.697),True)
    panel(42.923,18.341,17.911,1.181,2.181,22.03,(1.,.912,.817))
    panel(19.221,18.431,18.428,3.051,6.31,74.16,(.891,.953,1.))
    panel(19.527,14.912,18.283,.938,1.317,38.762,(.917,.944,1.))
    # Recessed side light from the glazed atrium. Its projected size and position
    # stay tied to the doorway, also for specular and grazing transmission paths.
    area=b.data.lights.new('回廊窗侧漫射','AREA');area.energy=84.9;area.shape='RECTANGLE'
    area.size=2.276;area.size_y=2.843;area.color=(.746,.885,1.)
    spill=k.instance('采光廊过渡光',area,(17.186,15.228,16.478))
    spill.rotation_euler=(Vector((20.821,15.857,15.775))-spill.location).to_track_quat('-Z','Y').to_euler()
    spill.visible_camera=False;spill.visible_transmission=False
    panel(16.211,16.171,18.532,1.948,6.484,615.,(.778,.88,1.))
    panel(15.912,16.38,18.269,.182,4.013,77.28,(.906,.938,1.),True)
    panel(12.792,17.693,18.021,3.45,5.,382.,(.773,.88,1.))
    panel(22.842,7.301,2.959,9.81,6.325,339.,(.761,.867,1.))
    panel(35.187,87.903,3.098,18.866,7.723,1049.,(.991,.962,.919))
    panel(-30.997,11.50,3.519,26.361,14.561,2146.,(.93,.969,1.))
    panel(-34.002,18.071,18.128,32.718,8.462,1341.,(1.,.909,.758))
    panel(0,48.804,18.011,11.205,37.166,2591.,(.945,.961,1.))
    k.group('91 公共照明/展厅轨道灯')
    spec=b.data.lights.new('展画洗墙 32W','SPOT')
    spec.energy=32.;spec.color=(1.,.838,.687);spec.spot_size=1.386
    spec.spot_blend=.823;spec.shadow_soft_size=.089
    gallery={}
    for i,(p,t) in enumerate(spots):
        if options.get('zone')=='gallery' and p[2]<16:continue
        light=spec
        if p[2]>16:
            key=(round(p[0]*12.19)+round(p[1]*2.311))%5
            if key not in gallery:
                lamp=b.data.lights.new('书画斜射 · 暖白','SPOT')
                lamp.energy=(88,137,79,147,121)[key]
                lamp.color=(1.,.733+key*.012,.483+.027*key)
                lamp.spot_size=(.865,1.059,.896,1.113,.983)[key];lamp.spot_blend=.924;lamp.shadow_soft_size=.034
                gallery[key]=lamp
            light=gallery[key]
        ob=k.instance('轨道射灯 %02d'%(i+1),light,p)
        ob.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    for x in [-89.,-81.,-72.,-67.]:panel(x,39.6,3.557,4.535,9.645,194.,(.935,.919,1.))
    for y in (34.,48.,62.):panel(0,y,19.56,11.,13.,4969.,(.874,.941,1.))
    sc.cycles.transparent_max_bounces=96
    sc.cycles.transmission_bounces=8
    sc.cycles.max_bounces=max(9,sc.cycles.max_bounces)


def planters(b,k,m,folder,used):
    for key,file,mapping in [('moss','rock_moss_set_01',None),('claypot','potted_plant_02_pot',None),
                             ('pothos','potted_plant_02_leaves','alpha'),('bloom','periwinkle_plant','opacity')]:
        if key not in used:continue
        sh=m.shade(key+' • 实测纹理',key,(.3,.366,.186),.694)
        coord=m.node('TexCoord')
        def tex(path,gray=False):
            im=k.D.images.load(str(folder/'textures'/path),check_existing=True)
            if gray:im.colorspace_settings.name="Non-Color"
            im.pack();im.filepath='//assets/'+path
            node=m.node('TexImage',image=im)
            m.feed(node.inputs['Vector'],coord.outputs['UV']);return node.outputs['Color']
        detail='2k' if key=='pothos' else '1k'
        diffuse=tex(file+'_diff_'+detail+'.jpg')
        m.feed(sh.inputs[0],diffuse)
        if key in ('pothos','claypot'):
            normal=m.node('NormalMap')
            m.feed(normal.inputs['Color'],tex(file+'_nor_gl_'+detail+'.jpg',True))
            m.feed(normal.inputs['Strength'],.764 if key=='pothos' else .642)
            m.feed(sh.inputs['Normal'],normal.outputs['Normal'])
            m.feed(sh.inputs['Roughness'],tex(file+'_rough_1k.jpg',True))
            if key=='pothos':
                # Age, chlorophyll, vein contrast and speckling vary per complete leaf.
                u=m.node('SeparateXYZ');m.feed(u.inputs[0],coord.outputs['UV'])
                age=m.val('MULTIPLY',m.val('FLOOR',u.outputs[0]),1./21.)
                canopy=m.noise(coord.outputs['Object'],11.46,3)
                stipple=m.noise(coord.outputs['Object'],144.,3)
                yellow=m.mix((.43,.766,.693,1.),(1.349,1.072,.678,1.),age)
                veins=m.remap(diffuse,.08,.351,0.,1.)
                soft=m.mix(diffuse,(.047,.104,.035,1.),m.val('MULTIPLY',veins,m.remap(age,.0,1.,.876,.263)))
                color=m.mix(soft,yellow,.94,'MULTIPLY')
                shade=m.val('MULTIPLY',m.remap(canopy,.161,.798,.686,1.378),m.remap(stipple,.183,.794,.858,1.164))
                living=m.vec('SCALE',color,shade)
                blemish=m.val('MULTIPLY',m.remap(stipple,.71,.791,0.,.82),m.remap(canopy,.451,.736,.0,1.))
                old=m.remap(age,.411,.927,0.,.771)
                dried=m.val("MULTIPLY",m.remap(canopy,.641,.757,.0,1.),old)
                wet=m.val('MULTIPLY',m.remap(stipple,.687,.797,0.,.511),old)
                ageSpots=m.val('MAXIMUM',m.val('MULTIPLY',dried,m.remap(stipple,.16,.677,.21,.869)),wet)
                c=m.mix(living,(.241,.116,.037,1.),ageSpots)
                diffuse=m.mix(c,(.158,.086,.021,1.),blemish)
                m.feed(sh.inputs[0],diffuse)
                m.feed(sh.inputs['IOR'],1.425)
                m.feed(sh.inputs['Coat Weight'],m.remap(age,0.,1.,.291,.145))
                m.feed(sh.inputs['Coat Roughness'],.245)
                through=m.node('BsdfTranslucent');m.feed(through.inputs[0],m.vec('MULTIPLY',diffuse,(1.36,1.055,.613)))
                m.feed(through.inputs['Normal'],normal.outputs['Normal'])
                wrap=m.node('MixShader');m.feed(wrap.inputs[0],.226)
                m.feed(wrap.inputs[1],sh.outputs[0]);m.feed(wrap.inputs[2],through.outputs[0])
                m.feed(m.out.inputs[0],wrap.outputs[0])
        else:m.bump(diffuse,.0072 if key=='moss' else .00127,.452)
        if mapping:
            a=tex(file+'_'+mapping+'_1k.png',True)
            if key!='pothos':m.feed(sh.inputs['Alpha'],a)
            else:
                clear=m.node('BsdfTransparent');combine=m.node('MixShader')
                m.feed(combine.inputs[0],a);m.feed(combine.inputs[1],clear.outputs[0]);m.feed(combine.inputs[2],wrap.outputs[0])
                m.feed(m.out.inputs[0],combine.outputs[0])
        m.layout()


def atmosphere(sc):
    """Mix scene-linear aerial perspective before lens effects, preserving the HDR sky."""
    sc.view_layers[0].use_pass_mist=True
    sc.view_layers[0].use_pass_z=True
    world=sc.world
    mist=world.mist_settings
    mist.start=136;mist.depth=1164;mist.falloff='QUADRATIC'
    color=(.682,.824,.96,1.)
    nt=world.node_tree
    def node(t,x,y):
        n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
    xyz=node('SeparateXYZ',-628,-205)
    tc=next(n for n in nt.nodes if n.type=='TEX_COORD')
    nt.links.new(tc.outputs['Generated'],xyz.inputs['Vector'])
    horizon=node('MapRange',-374,-198)
    horizon.clamp=True;horizon.interpolation_type='SMOOTHSTEP'
    for i,v in enumerate([.014,.173,1.,0.]):horizon.inputs[1+i].default_value=v
    nt.links.new(xyz.outputs['Z'],horizon.inputs[0])
    path=node('LightPath',-381,-532)
    camera=node('Math',-118,-225);camera.operation='MULTIPLY'
    nt.links.new(horizon.outputs[0],camera.inputs[0])
    nt.links.new(path.outputs['Is Camera Ray'],camera.inputs[1])
    mix=node('MixRGB',76,-28);mix.inputs[2].default_value=color
    bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    sky=bg.inputs[0].links[0].from_socket
    nt.links.new(camera.outputs[0],mix.inputs[0]);nt.links.new(sky,mix.inputs[1])
    nt.links.new(mix.outputs[0],bg.inputs[0])
    bg.location=(305,100)
    next(n for n in nt.nodes if n.type=='OUTPUT_WORLD').location=(593,119)
    for i in range(3):mix.inputs[2].default_value[i]=color[i]/bg.inputs[1].default_value
    graph=sc.compositing_node_group
    render=next(n for n in graph.nodes if n.bl_idname=='CompositorNodeRLayers')
    render.location=(-1390,173)
    def comp(t,x,y,label):
        n=graph.nodes.new('ShaderNode'+t);n.location=(x,y);n.label=label
        return n
    valid=comp('Math',-1130,-192,'保留原有天空')
    valid.operation='LESS_THAN';valid.inputs[1].default_value=2600
    graph.links.new(render.outputs['Depth'],valid.inputs[0])
    weight=comp('Math',-925,-72,'空气透视')
    weight.operation='MULTIPLY'
    graph.links.new(render.outputs['Mist'],weight.inputs[0]);graph.links.new(valid.outputs[0],weight.inputs[1])
    blend=comp('Mix',-665,136,'远景散射光');blend.data_type='RGBA'
    blink=next(n for n in graph.nodes if n.bl_idname=='CompositorNodeGlare')
    blend.inputs[7].default_value=color
    # Only filter the stochastic distance matte, never the rendered details.
    matte=graph.nodes.new('CompositorNodeBlur')
    matte.location=(-692,-271);matte.label='柔化树隙与远空的距离遮罩'
    matte.inputs['Size'].default_value=(2.45,2.45)
    graph.links.new(weight.outputs[0],matte.inputs[0])
    graph.links.new(matte.outputs[0],blend.inputs[0])
    graph.links.new(render.outputs['Image'],blend.inputs[6])
    graph.links.new(blend.outputs[2],blink.inputs['Image'])

