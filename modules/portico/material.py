"""Granite from scanned mineral colour, construction-scale seams, local dirt and rain wash."""
import bpy as b
from pathlib import Path
from .kit import D,M
def feed(input,value):
    if isinstance(value,b.types.NodeSocket):nt.links.new(value,input)
    else:input.default_value=value
def node(kind,**props):
    x=nt.nodes.new("ShaderNode"+kind)
    for k,v in props.items():setattr(x,k,v)
    return x
def val(op,a,b=0,c=0,clip=False):
    x=node("Math",operation=op,use_clamp=clip);feed(x.inputs[0],a);feed(x.inputs[1],b);feed(x.inputs[2],c)
    return x.outputs[0]
def vec(op,a,v):
    x=node("VectorMath",operation=op);feed(x.inputs[0],a)
    feed(x.inputs["Scale"] if op=="SCALE" else x.inputs[1],v)
    return x.outputs[0]
def image(name,coords,box=True):
    tex=node("TexImage",image=images[name],projection="BOX" if box else "FLAT",interpolation="Linear")
    if box:tex.projection_blend=.024
    feed(tex.inputs["Vector"],coords)
    return tex.outputs["Color"]
def noise(coords,scale,depth=3,rough=.55):
    n=node("TexNoise",noise_dimensions="3D")
    feed(n.inputs["Vector"],coords);feed(n.inputs["Scale"],scale)
    feed(n.inputs["Detail"],depth);feed(n.inputs["Roughness"],rough)
    return n.outputs["Fac"]
def mix(a,b,f,mode="MIX"):
    x=node("MixRGB",blend_type=mode)
    feed(x.inputs[0],f);feed(x.inputs[1],a);feed(x.inputs[2],b)
    return x.outputs[0]
def remap(a,lo,hi,x,y):
    m=node("MapRange",clamp=True)
    for i,v in enumerate([a,lo,hi,x,y]):feed(m.inputs[i],v)
    return m.outputs[0]
def shade(name,key,col,rough=.52,metal=0,emit=None):
    global nt,bs,mat,out
    mat=M[key]=D.materials.new(name)
    mat.diffuse_color=(*col,1)
    mat.use_nodes=True
    nt=mat.node_tree;bs=nt.nodes.get("Principled BSDF");out=nt.nodes.get("Material Output")
    feed(bs.inputs["Base Color"],(*col,1));feed(bs.inputs["Roughness"],rough);feed(bs.inputs["Metallic"],metal)
    if emit:
        feed(bs.inputs["Emission Color"],(*col,1));feed(bs.inputs["Emission Strength"],emit)
    return bs
def layout():
    # Build a readable right-to-left shader graph after the final connections are known.
    ranks={}
    def walk(n,i):
        if ranks.get(n,-1)>=i:return
        ranks[n]=i
        for p in n.inputs:
            for l in p.links:walk(l.from_node,i+1)
    walk(out,0)
    positions={}
    for n,i in ranks.items():
        y=positions.get(i,300);n.location=(460-312*i,y)
        positions[i]=y-(695 if n.type=="BSDF_PRINCIPLED" else 545 if n.type in ("TEX_IMAGE","TEX_NOISE","MAP_RANGE") else 318)
def bump(source,amp,strength):
    x=node("Bump")
    feed(x.inputs["Height"],source);feed(x.inputs["Distance"],amp);feed(x.inputs["Strength"],strength)
    feed(bs.inputs["Normal"],x.outputs["Normal"])
def granite(key,name,base,wear,rough,sigma):
    shade(name,key,base,rough)
    tc=node("TexCoord")
    pos=tc.outputs["Object"]
    gen=tc.outputs["Generated"]
    world=node("NewGeometry").outputs["Position"]
    seed=node("ObjectInfo").outputs["Random"]
    randomizer=node("TexWhiteNoise",noise_dimensions="1D");feed(randomizer.inputs["W"],seed)
    offset=randomizer.outputs["Color"]
    mapping=vec("ADD",pos,offset)
    # Use one ungrouted section of a scanned tile. Joints are three dimensional architectural details.
    k=vec("FRACTION",vec("SCALE",mapping,1.58),(.0,.0,.0))
    k=vec("ADD",vec("SCALE",k,.307),(.014,.012,.012))
    grains=image("grain",k)
    intensity=remap(grains,.024,.31,.36,1.29)
    grains2=val("MULTIPLY_ADD",intensity,sigma,1-sigma*.84)
    speckle=noise(pos,450,2,.66)
    scatter=val("MULTIPLY",grains2,remap(speckle,.28,.72,.89,1.08))
    mottle=image("wash",vec("SCALE",mapping,.435))
    mottled=remap(mottle,.08,.52,.79,1.136)
    change=remap(seed,0,1,.843,1.123)
    dirty=image("patina",vec("SCALE",world,.214))
    stains=remap(dirty,.025,.53,1,.04)
    xyz=node("SeparateXYZ");feed(xyz.inputs[0],gen)
    z=xyz.outputs[2]
    vertical=vec("MULTIPLY",world,(3.2,3.2,.69))
    streak=remap(noise(vertical,1.46,5,.64),.441,.626,.035,1.)
    ends=val("MAXIMUM",val("POWER",z,12.),val("POWER",val("SUBTRACT",1,z),5.5))
    edge=val("MULTIPLY",ends,streak)
    if key in ("step","scarp","base","ground"):
        # Rain accumulated under the bullnose, lower courses, and along the edge of the flight.
        sep=node("SeparateXYZ");feed(sep.inputs[0],world)
        xabs=val("ABSOLUTE",sep.outputs[0])
        margins=remap(xabs,6.,10.8,.16,1)
        rain=val("MULTIPLY",streak,val("ADD",.2,margins))
        edge=val("ADD",val("MULTIPLY",edge,.77),val("MULTIPLY",rain,.80))
    coat=val("MULTIPLY",val("ADD",val("MULTIPLY",stains,.48),edge),wear,clip=True)
    if key in ("ash","scarp","tread","step"):
        mask=remap(noise(vec("MULTIPLY",world,(1.9,1.8,.59)),1.58,6,.71),.524,.715,0.,1.)
        narrow=remap(noise(vec("MULTIPLY",world,(5.3,5.3,.64)),3.9,6,.67),.413,.584,.085,1.)
        mould=val("MULTIPLY",mask,narrow)
        weather=val("MULTIPLY",mould,.914 if key=="step" else (.31 if key=="ash" else .52))
        coat=val("ADD",coat,weather,clip=True)
    texture=val("MULTIPLY",val("MULTIPLY",scatter,mottled),change)
    dusty=mix((*base,1),(.024,.019,.011,1),coat)
    feed(bs.inputs["Base Color"],vec("SCALE",dusty,texture))
    feed(bs.inputs["Roughness"],val("ADD",remap(grains,.012,.25,rough+.12,rough-.058),
        val("MULTIPLY",coat,.16),clip=True))
    bump(val("ADD",remap(grains,0,.32,0,.43),val("MULTIPLY",speckle,.54)),.0036 if key in ("step","ground") else .0021,.58)
    layout()
def clear(key,title,shade_color,factor,rough):
    shade(title,key,shade_color,rough)
    tc=node("TexCoord")
    pos=tc.outputs["Object"];g=node("NewGeometry").outputs["Position"]
    dirty=image("stain",vec("SCALE",pos,.54))
    feed(bs.inputs["Roughness"],remap(dirty,.028,.51,rough+.007,rough))
    feed(bs.inputs["Transmission Weight"],1.)
    feed(bs.inputs["IOR"],1.614)
    warped=noise(g,.78,2,.5)
    bump(warped,.009,.325)
    trans=node("BsdfTransparent")
    feed(trans.inputs["Color"],(*shade_color,1))
    cut=node("MixShader")
    lp=node("LightPath")
    fc=val("MAXIMUM",lp.outputs["Is Shadow Ray"],factor)
    feed(cut.inputs[0],fc);feed(cut.inputs[1],bs.outputs[0]);feed(cut.inputs[2],trans.outputs[0]);feed(out.inputs[0],cut.outputs[0])
    layout()
def metal(key,title,col,rough,met=.9,emit=0):
    shade(title,key,col,rough,met,emit)
    p=node("TexCoord").outputs["Object"]
    f=noise(vec("MULTIPLY",p,(1.85,1.85,12)),43,2)
    feed(bs.inputs["Roughness"],remap(f,.18,.83,rough*.72,rough*1.45))
    bump(f,.00024,.21)
    layout()
def setup(folder,options):
    global images
    images={}
    maps={"grain":"granite_tile_03_diff_"+options.get("detail","1k")+".jpg","wash":"dirty_concrete_diff_1k.jpg",
          "stain":"concrete_wall_006_diff_1k.jpg","patina":"concrete_floor_02_diff_1k.jpg"}
    for n,file in maps.items():
        im=D.images.load(str(folder/file),check_existing=True)
        im.pack();im.filepath="//assets/"+file;images[n]=im
    for spec in [
        ("ash","灰白花岗岩 • 外墙干挂",(.505,.483,.452),.205,.455,.777),
        ("scarp","花岗岩 • 受雨侧墙",(.49,.465,.415),.242,.51,.75),
        ("step","芝麻灰 • 火烧面踏步",(.473,.434,.39),.707,.58,1.34),
        ("tread","浅灰花岗岩 • 鼻口",(.551,.507,.438),.178,.43,1.05),
        ("ground","板岩 • 平台",(.33,.313,.273),.514,.38,1.23),
        ("base","深色基座 • 积尘",(.247,.221,.185),.61,.61,.86),
        ("wall","门厅与侧墙",(.434,.427,.389),.16,.46,.49),
        ("black","题额 • 黑金砂",(.018,.015,.014),.06,.23,.92)]:
        granite(*spec)
    clear("plate","低铁玻璃 • 通高幕墙",(.555,.747,.773),.088,.0051)
    clear("upper","防晒镀膜玻璃",(.413,.658,.778),.014,.009)
    feed(bs.inputs["Metallic"],.219)
    feed(bs.inputs["IOR"],1.745)
    clear("dark","夹层玻璃 • 阅览区",(.48,.738,.82),.032,.022)
    clear("door","钢化玻璃 • 门片",(.67,.836,.879),.073,.006)
    metal("inox","发纹不锈钢",(.52,.525,.5),.245)
    metal("mirror","驳接件 • 抛光钢",(.65,.64,.61),.12)
    metal("alu","氟碳铝 • 银灰框",(.31,.324,.31),.31,.7)
    metal("anod","氧化深灰铝",(.066,.069,.068),.28,.73)
    metal("gold","题字 • 锤纹贴金",(.965,.59,.16),.19,.941,.18)
    metal("bronze","拉丝香槟铜",(.43,.277,.119),.31,.83)
    for key,name,rgb,rough,em in [
        ("paint","哑光铝扣板",(.49,.47,.432),.41,0),
        ("joint","嵌缝胶",(.038,.038,.034),.77,0),
        ("void","遮光内衬",(.012,.014,.014),.82,0),
        ("cement","水泥灰",(.169,.161,.145),.86,0),
        ("warm","米色吸音板",(.47,.421,.341),.73,0),
        ("light","筒灯柔光罩",(1.,.815,.614),.35,8.),
        ("tube","阅览区灯带",(1.,.867,.74),.38,4.7),
        ("guide","地脚灯磨砂罩",(.68,.71,.666),.38,0),
        ("screen","室内隔帘",(.21,.235,.233),.59,0),
        ("wood","红榉木门",(.177,.049,.024),.46,0),
        ("hot","消防红",(.392,.017,.009),.38,0),
        ("cream","磨砂防撞贴",(.64,.683,.65),.41,0),
        ("teal","导视蓝绿",(.012,.108,.115),.37,0)]:
        shade(name,key,rgb,rough,0,em)
        if key=="paint":
            coord=node("TexCoord")
            grime=image("stain",vec("SCALE",coord.outputs["Object"],.577))
            side=node("SeparateXYZ");feed(side.inputs[0],coord.outputs["Generated"])
            z=side.outputs["Z"]
            top=val("POWER",z,4.4)
            edge=val("MAXIMUM",top,val("POWER",val("SUBTRACT",1,z),11.8))
            w=node("NewGeometry").outputs["Position"]
            variation=remap(noise(vec("MULTIPLY",w,(12.,12.,.728)),1.51,4,.65),.426,.689,.091,.97)
            amount=val("MULTIPLY",variation,edge)
            a=remap(grime,.026,.63,.765,1.057)
            cover=remap(node("ObjectInfo").outputs["Random"],0,1,.928,1.094)
            tone=val("MULTIPLY",val("SUBTRACT",a,val("MULTIPLY",amount,.265)),cover)
            feed(bs.inputs[0],vec("SCALE",rgb,tone))
            feed(bs.inputs["Metallic"],.148)
            bump(noise(w,17,4),.0007,.387);layout()
    return images
