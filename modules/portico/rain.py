"""One weather change shared by the same camera-independent scene. Last still only."""
from .kit import *
from . import material as m
def switch(channel,value,path="default_value"):
    day=getattr(channel,path)
    day=tuple(day) if hasattr(day,"__len__") else day
    channel.keyframe_insert(data_path=path,frame=3)
    setattr(channel,path,value)
    channel.keyframe_insert(data_path=path,frame=4)
    setattr(channel,path,day)
def wet(code):
    obj=M[code]
    nt=m.nt=obj.node_tree;bs=nt.nodes.get("Principled BSDF")
    m.out=nt.nodes.get("Material Output")
    tc=m.node("NewGeometry");p=tc.outputs["Position"]
    s=m.node("SeparateXYZ");m.feed(s.inputs[0],tc.outputs["Normal"])
    day=m.node("Value");day.label="雨后水膜";day.outputs[0].default_value=0.
    switch(day.outputs[0],1.)
    upward=m.remap(s.outputs[2],.45,.989,0,1)
    wetness=day.outputs[0]
    puddle=m.noise(m.vec("MULTIPLY",p,(.68,.92,1.8)),1.71,6,.616)
    low=m.remap(puddle,.464,.627,.996,.196)
    wet=m.val("MULTIPLY",wetness,upward)
    reflection=m.val("MULTIPLY",low,wet)
    if code=="ground":
        # The slab nearest the recessed doors is partly sheltered.
        xyz=m.node("SeparateXYZ");m.feed(xyz.inputs[0],p)
        rain=m.remap(xyz.outputs[1],-4.48,2.64,1,.27)
        wet=m.val("MULTIPLY",wet,rain)
        reflection=m.val("MULTIPLY",low,wet)
    original=bs.inputs["Base Color"].links[0].from_socket
    tint=m.val("MULTIPLY_ADD",wetness,-.303,1)
    m.feed(bs.inputs["Base Color"],m.vec("SCALE",original,m.val("SUBTRACT",tint,m.val("MULTIPLY",reflection,.188))))
    rough=bs.inputs["Roughness"].links[0].from_socket
    grain=m.noise(p,16,4,.61)
    spec=m.remap(grain,.23,.786,.038,.18)
    wetrough=m.val("MULTIPLY",spec,m.remap(low,.05,.92,1.34,.59))
    m.feed(bs.inputs["Roughness"],m.mix(rough,wetrough,wet))
    m.feed(bs.inputs["Coat Weight"],m.val("MULTIPLY",wet,m.remap(low,.09,.97,.49,1)))
    m.feed(bs.inputs["Coat IOR"],1.335)
    m.feed(bs.inputs["Coat Roughness"],m.remap(low,.08,.97,.106,.012))
    rip=m.node("Bump")
    rip.inputs["Distance"].default_value=.001165;rip.inputs["Strength"].default_value=.358
    m.feed(rip.inputs["Height"],m.noise(p,8.5,3,.51))
    m.feed(bs.inputs["Coat Normal"],rip.outputs["Normal"])
    m.layout()
def setup(folder,options):
    s=b.context.scene
    s.frame_start=1;s.frame_end=4
    nt=s.world.node_tree
    bg=nt.nodes.get("Background")
    m.nt=nt
    sky=m.node("TexEnvironment")
    sky.location=(-601,-232)
    file=options.get("night_sky","kloppenheim_06_2k.hdr")
    img=D.images.load(str(folder/file));img.pack();img.filepath="//assets/"+file
    sky.image=img
    mapping=m.node("Mapping");mapping.location=(-911,-258)
    mapping.inputs["Rotation"].default_value=(0,0,math.radians(options.get("night_turn",178)))
    tc=next(n for n in nt.nodes if n.type=="TEX_COORD")
    m.feed(mapping.inputs[0],tc.outputs["Generated"])
    m.feed(sky.inputs[0],mapping.outputs[0])
    t=m.node("MixRGB",blend_type="MULTIPLY");t.location=(-317,-301)
    m.feed(t.inputs[0],.86);m.feed(t.inputs[1],sky.outputs[0])
    m.feed(t.inputs[2],(.599,.691,1.,1))
    dusk=m.node("Background");dusk.label="薄暮";dusk.location=(-37,-313)
    m.feed(dusk.inputs[0],t.outputs[0]);m.feed(dusk.inputs[1],options.get("night_strength",.338))
    mix=m.node("MixShader");mix.location=(239,62)
    mix.inputs[0].default_value=0.
    switch(mix.inputs[0],1.)
    m.feed(mix.inputs[1],bg.outputs[0]);m.feed(mix.inputs[2],dusk.outputs[0])
    out=next(n for n in nt.nodes if n.type=="OUTPUT_WORLD");out.location=(526,112)
    m.feed(out.inputs["Surface"],mix.outputs[0])
    for key in ["ground","step","tread","scarp"]:wet(key)
    for key,col,em in [("gold",(1.,.602,.201,1),1.014),("guide",(1.,.803,.536,1),6.05),("tube",(1.,.773,.477,1),9.4)]:
        shader=M[key].node_tree.nodes.get("Principled BSDF")
        switch(shader.inputs["Emission Color"],col)
        switch(shader.inputs["Emission Strength"],em)
    for lt in list(D.lights):
        switch(lt,239. if lt.name.startswith("入口灯") else 157. if lt.name.startswith("厅内") else 99.,"energy")
    group("08 薄暮照明/台阶与檐下")
    def night_light(name,loc,aim,energy,color,width,depth):
        lamp_obj=lamp(name,loc,aim,0,color,width,depth)
        switch(lamp_obj.data,energy,"energy")
        return lamp_obj
    for ob in list(D.objects):
        if ob.name.startswith("埋壁灯") and ob.type=="MESH":
            x,y,z=ob.location;sign=1 if x>0 else -1
            night_light("低位洗地灯",(x-sign*.056,y,z),(x-sign*.82,y-.027,z-.531),6.85,(1.,.713,.431),.175,.069)
    for x in [-11.44,-9.29,-3.33,0,3.33,9.29,11.44]:
        night_light("檐底筒灯",(x,-2.389,8.244),(x,-1.184,.11),225,(1.,.831,.608),.216,3.45)
    for x in [-9.94,-3.89,3.89,9.94]:
        night_light("门厅泛光",(x,1.775,8.01),(x,1.464,2.48),96,(1.,.781,.562),.23,1.191)
    for x in [-3,0,3]:
        night_light("门额洗光",(x,1.42,8.201),(x,2.363,6.984),12.3,(1.,.852,.686),1.43,.129)
    for x in (-6.35,6.35):
        night_light("盆栽轮廓光",(x,-3.521,7.72),(x,-1.31,1.65),74,(1.,.785,.568),.771,.617)
    group("08 薄暮照明/阅览暖光")
    # Use local emissive surfaces behind the glazing and shared materials. No point light per window.
    for i,color in enumerate([(.981,.516,.231),(.972,.698,.46),(.925,.619,.351)]):
        sh=m.shade("室内墙面反照 %d"%i,"rear"+str(i),(.245,.211,.149),.77)
        m.feed(sh.inputs["Emission Color"],(*color,1))
        switch(sh.inputs["Emission Strength"],[3.98,3.42,4.58][i])
    r=random.Random(1245)
    for a in [0]+[k*(10.775+8.25*j) for j in range(options.get("bays",4)) for k in [-1,1]]:
        front=2.39 if not a else 2.78 if abs(a)<11 else 3.44
        start=9.47 if abs(a)<11 else -5.45
        levels=2 if abs(a)<11 else 5
        tall=(19.85-start)/levels
        for j in range(levels):
            if r.random()<.216 and j!=levels-1:continue
            w=8.21 if a else 13.28
            z=start+tall*(j+.5)
            box("阅览室亮墙","rear"+str(r.randrange(3)),a,front+6.492,z,w,.067,tall-.35,.004)
            for i in [-1,1]:
                box("内侧隔屏","screen",a+i*w*.257,front+5.71,z,.163,1.51,tall-.16,.004)
    s.frame_set(1)


def puddles():
    # Millimetre-deep water over uneven paving. A darkened transmitted bed behind a Fresnel air-water interface.
    group("08 薄暮照明/平台浅积水")
    m.shade("水面 • 空气界面","water",(.963,.988,1.),.013,1)
    ray=m.node("NewGeometry")
    tex=ray.outputs["Position"]
    hi=m.noise(tex,31.,3,.535);lo=m.noise(tex,4.72,4,.6)
    src=m.val("ADD",lo,m.val("MULTIPLY",hi,.083))
    # Small radial disturbances from the last drips. All coordinates are spatial.
    for x,y,rad in [(-.247,-7.435,.087),(.245,-7.148,.122),(-2.417,-7.244,.082),(2.31,-7.5,.126)]:
        p=m.vec("SUBTRACT",tex,(x,y,.002))
        length=m.node("VectorMath",operation="LENGTH");m.feed(length.inputs[0],p)
        dist=length.outputs["Value"]
        pulse=m.val("SINE",m.val("MULTIPLY",dist,372.))
        envelope=m.remap(m.val("ABSOLUTE",m.val("SUBTRACT",dist,rad)),.001,.046,.163,0)
        src=m.val("ADD",src,m.val("MULTIPLY",pulse,envelope))
    m.bump(src,.0011,.354)
    fres=m.node("Fresnel")
    fres.inputs["IOR"].default_value=1.335
    bed=m.node("BsdfTransparent");bed.inputs["Color"].default_value=(.858,.884,.91,1.)
    wet=m.node("MixShader");m.feed(wet.inputs[0],fres.outputs[0]);m.feed(wet.inputs[1],bed.outputs[0]);m.feed(wet.inputs[2],m.bs.outputs[0])
    m.feed(m.out.inputs[0],wet.outputs[0]);m.layout()
    r=random.Random(4513)
    def body(x,y,a,b,yaw):
        n=236
        phase=[r.random()*6.28 for i in range(10)]
        coords=[(0,0,0)]
        faces=[]
        for j in range(n):
            t=2*pi*j/n
            c=1+sum(sin(t*k+phase[i])*h for i,(k,h) in enumerate([(3,.109),(5,.179),(7,.091),(13,.084),
                              (18,.043),(21,.022),(36,.022),(42,.013),(68,.014),(77,.012)]))
            coords.append((a*c*cos(t),b*c*sin(t),0))
            faces.append((0,1+j,1+(j+1)%n))
        part=sheet("雨洼","water",coords,faces)
        obj=instance("积水",part,(x,y,.002+r.uniform(-.00023,.00023)),rot=(0,0,yaw))
        obj.hide_render=True;switch(obj,False,"hide_render")
        obj.hide_viewport=True;switch(obj,False,"hide_viewport")
        return obj
    for x,y,a,b,yaw in [(-.051,-7.299,1.044,.544,.051),(-2.74,-7.12,.947,.494,.246),
                    (4.19,-7.414,1.083,.413,-.049),(2.184,-7.368,.837,.382,.138),
                    (-5.971,-6.712,1.142,.68,.562),(7.17,-6.378,.687,.36,.071),
                    (-2.257,-5.963,.761,.527,-.134),(.11,-5.69,.523,.449,.0313)]:
        body(x,y,a,b,yaw)
    for j in range(26):
        x=r.uniform(-7.62,7.85);y=r.uniform(-6.418,-4.07)
        if abs(x-(-2.257))<1.02 or abs(x-.11)<.81 or abs(x+5.97)<1.43 or abs(x-7.17)<.927:continue
        body(x,y,r.uniform(.08,.407),r.uniform(.04,.181),r.uniform(-.67,.67))
