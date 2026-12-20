"""The side terraces and the near tree line, kept in a separate loadable collection."""
from .kit import *
from . import material as m
def planted(folder,options):
    # Append only the selected mesh. Preserve original UV, alpha and normal maps.
    group("07 树列与侧畔/框景乔木")
    src=folder/"tree_small_02_1k.blend"
    with b.data.libraries.load(str(src),link=False,relative=True) as (data,chosen):
        chosen.objects=["tree_small_02_LOD1"]
    tree=chosen.objects[0]
    from . import kit
    kit.current.objects.link(tree)
    # Local copies sever weak append records. All instances share one resulting tree.
    for datablock in list(D.user_map()):
        if not datablock.library_weak_reference or datablock.library:continue
        if datablock.name.startswith("tree_small_02") or datablock==tree.data:
            duplicate=datablock.copy()
            datablock.user_remap(duplicate)
    tree.data.name="庭荫木 • 共享几何"
    r=random.Random(1967)
    sites=[(-21.4,-12.91,2.17),(-17.34,-21.73,1.88),(-30.44,-12.04,2.06),(-39.4,-13.52,2.59),
              (21.963,-13.191,2.452),(17.383,-21.53,2.06),(33.0,-13.7,2.52),(43,-13,2.23),
              (-22.6,-32.76,2.89),(23.1,-32.35,2.63),(-32.82,-31.91,2.67),(34.79,-32.54,2.93)]
    for i,(x,y,k) in enumerate(sites):
        ob=tree if not i else tree.copy()
        if i:kit.current.objects.link(ob)
        ob.hide_render=False;ob.hide_viewport=False
        ob.name="庭荫木 · %02d"%(i+1)
        ob.location=(x,y,-4.978 if abs(y)<27 else -5.521)
        ob.rotation_euler=(r.uniform(-.112,.095),r.uniform(-.089,.083),r.uniform(-pi,pi))
        ob.scale=(k,k,k*r.uniform(.91,1.053))
    for im in D.images:
        if im.source=="FILE" and im.users>0 and not im.packed_file:
            path=Path(im.filepath.replace("\\","/")).name
            im.filepath=str(folder/"textures"/path)
            im.reload();im.pack()
            im.filepath="//assets/trees/"+path
    group("07 树列与侧畔/栽植池和侧廊")
    m.shade("树下土壤","bed",(.045,.049,.017),.831)
    m.shade("草地","lawn",(.108,.153,.032),.784)
    for s in [-1,1]:
        box("绿化池","bed",s*33.6,-14.77,-5.371,33.98,19.19,.981,.04)
        box("树池收边","scarp",s*16.636,-14.77,-5.173,.315,19.718,.982,.017)
        for x in centers(16.5,51,23):
            box("池缘","ash",s*x,-24.441,-5.202,1.494,.382,.837,.011)
            box("池缘压顶","ash",s*x,-24.427,-4.761,1.494,.425,.092,.006)
        box("远景草坪","lawn",s*48.2,-84.81,-5.692,65,109.92,.285)
        box("入口平台侧梁","cement",s*12.674,-10.767,-2.844,3.675,5.734,5.41)
        for z in centers(-5.56,1.351,7):
            box("挡墙返边","wall",s*14.452,-10.739,z,.19,5.708,.981,.007)
        for x in centers(10.848,14.54,3):
            for z in centers(-5.56,1.351,7):
                box("挡墙前板","scarp",s*x,-13.661,z,1.222,.114,.981,.006)
        box("台上压边","ash",s*12.68,-10.715,1.376,3.756,5.922,.072,.007)
        box("下层挑台","cement",s*13.631,-17.733,-3.182,5.436,7.909,4.574)
        for x in centers(10.831,16.34,5):
            for z in centers(-4.172,-.856,3):box("下挡墙","scarp",s*x,-21.684,z,1.092,.089,1.095,.005)
        for y in centers(-21.72,-13.72,7):
            for z in centers(-5.56,-.868,4):box("下层挂板","ash",s*16.336,y,z,.134,1.134,1.164,.005)
        box("挑台压边","ash",s*13.631,-17.708,-.846,5.529,8.042,.081,.006)


def understorey(folder):
    """An evergreen border. Four UV-scanned branch masters, instanced at varied angles."""
    group("07 树列与侧畔/树池绿篱")
    from . import kit
    r=random.Random(1413)
    source=folder/"shrub_04_1k.blend"
    with b.data.libraries.load(str(source),link=False,relative=True) as (a,names):
        names.objects=["shrub_04_"+k+"_LOD2" for k in "abcd"]
    branches=list(names.objects)
    for obj in branches:kit.current.objects.link(obj)
    for db in list(D.user_map()):
        if db.library_weak_reference and not db.library:
            duplicate=db.copy()
            db.user_remap(duplicate)
    for im in D.images:
        if im.source=="FILE" and im.users>0 and not im.packed_file:
            filename=Path(im.filepath.replace("\\","/")).name
            im.filepath=str(folder/"textures"/filename)
            im.reload();im.pack();im.filepath="//assets/shrub/"+filename
    order=0
    def shrub(x,y,h,tilt,yaw):
        nonlocal order
        if order<len(branches):obj=branches[order]
        else:
            obj=r.choice(branches).copy();kit.current.objects.link(obj)
        obj.hide_render=False;obj.hide_viewport=False
        obj.name="绿篱枝条";obj.location=(x,y,-4.94)
        obj.rotation_euler=(tilt,r.uniform(-.289,.324),yaw)
        obj.scale=(h*r.uniform(1.11,1.63),h*r.uniform(1.114,1.69),h)
        order+=1
    for side in [-1,1]:
        for i in range(85):
            for j in range(3):
                x=side*(16.94+j*.25+r.uniform(-.14,.14))
                y=-5.62-i*.214+r.uniform(-.091,.105)
                h=r.uniform(2.75,4.58)+.496*sin(y*1.43)
                shrub(x,y,h,r.uniform(-.65,.687),r.uniform(0,2*pi))
        for i in range(71):
            x=side*(17.11+i*.211)
            for j in range(2):
                y=-23.91+j*.28+r.uniform(-.121,.096)
                h=r.uniform(2.64,4.25)+.449*sin(x*1.59)
                shrub(x,y,h,r.uniform(-.71,.68),r.uniform(0,2*pi))
        # True dirt cutouts and raised granite rims around the forward trees.
        for x,y in ([(22.6,-32.76),(32.82,-31.91)] if side==-1 else [(23.1,-32.35),(34.79,-32.54)]):
            for k in [-1,1]:
                box("树穴立缘","base",side*x+k*1.117,y,-5.506,.139,2.307,.314,.014)
                box("树穴端缘","base",side*x,y+k*1.083,-5.506,2.099,.138,.314,.014)
            box("土面","soil",side*x,y,-5.55,2.116,2.131,.148)
