"""Native, packed Cycles scene assembled from the same survey as the browser viewer."""
from pathlib import Path
import json, math
from math import sin,cos,pi
def texture_name(key,cat):
    # Materials and sources have separate identifiers. Lawn, for example, shares the grass scan.
    if cat==27:return 'hall'
    if cat in (28,31):return 'oak'
    if cat==4:return 'hall' if key!='court' else 'patina'
    if cat==5:return 'deck' if key in ('oakfloor','deck') else 'oak'
    if cat==7:return 'asphalt' if key=='asphalt' else 'wash'
    if cat==8:return 'meadow' if key=='meadow' else 'grass'
    return {9:'bark',17:'deck',19:'hall'}.get(cat)
def materials(b,palette,folder,opt):
    from portico import kit as k, material as m
    from campus.palette import rgb
    m.setup(folder,opt)
    m.granite('ground','板岩 • 日照平台',(.383,.361,.324),.143,.419,.792)
    names={'oak':'橡木 • 书架','ash':'白麻花岗岩','oakfloor':'木地板','lawn':'草坪','pave':'广场铺装',
           'hall':'通廊石材','lake':'九龙湖','water':'月牙湾','roof':'屋面卷材','deck':'防腐木'}
    files={'oak':'oak_veneer_01','deck':'wood_floor_deck','grass':'grass_ground','meadow':'leafy_grass',
           'asphalt':'asphalt_02','hall':'terrazzo_tiles','bark':'japanese_camphor_bark'}
    used={texture_name(key,v[4]) for key,v in palette.items()}
    for key,f in files.items():
        if key not in used:continue
        im=k.D.images.load(str(folder/(f+'_diff_1k.jpg')),check_existing=True)
        im.pack();im.filepath='//assets/'+f+'_diff_1k.jpg';m.images[key]=im
    detail={}
    if any(v[-1]==31 for v in palette.values()):
        detail.update(veneer='oak_veneer_01_diff_2k.jpg',pores='oak_veneer_01_rough_1k.jpg')
    if 'matfloor' in palette:detail['floorfine']='terrazzo_tiles_rough_1k.jpg'
    for key,f in detail.items():
        im=k.D.images.load(str(folder/f),check_existing=True)
        if key!='veneer':im.colorspace_settings.name='Non-Color'
        im.pack();im.filepath='//assets/'+f;m.images[key]=im
    for key,(col,r,met,em,cat) in palette.items():
        if key in k.M or cat==18:continue
        if key in ('albumcase','museumglass'):
            from campus.finishes import glazing
            glazing(m,key);continue
        if key=='glassbooth':m.clear(key,'朗读亭隔音玻璃',(.798,.917,.878),.067,.011);continue
        if key=='optiglass':m.clear(key,'低铁白玻璃',(.862,.943,.959),.031,.004);continue
        if key=='skyglass':m.clear(key,'天窗双层玻璃',(.62,.72,.76),.052,.009);continue
        c=rgb(col)
        sh=m.shade(names.get(key,key),key,c,r,met,em)
        pos=m.node('TexCoord').outputs['Object']
        def stamp(name,scale,ratio,amplitude):
            tex=m.image(name,m.vec('SCALE',pos,scale))
            m.feed(sh.inputs[0],m.mix((*c,1),tex,ratio))
            m.bump(tex,amplitude,.43)
        if key in ('drycrumb','humus','mulch','perlite'):
            mineral=m.noise(pos,387.,3)
            moss=m.noise(pos,67.,4)
            m.feed(sh.inputs[0],m.vec('SCALE',c,m.val('MULTIPLY',m.remap(mineral,.197,.768,.416,1.641),m.remap(moss,.217,.783,.571,1.378))))
            m.bump(m.val('ADD',mineral,moss),.0031,.674)
        if cat in (33,34):
            from campus.finishes import diffuser
            diffuser(m,sh,cat,em)
        if cat==29:
            fine=m.noise(m.vec('MULTIPLY',pos,(1.26,1.3,24.27)),107.34,2)
            m.feed(sh.inputs[0],m.vec('SCALE',c,m.remap(fine,.147,.879,.781,1.082)))
            m.bump(fine,.00023,.423)
        if cat==30:
            m.feed(sh.inputs['IOR'],1.518)
            m.feed(sh.inputs['Coat Weight'],.683)
            m.feed(sh.inputs['Coat Roughness'],.056)
        if cat==19:
            stamp('hall',.34,.224,.00015)
            m.feed(sh.inputs['Roughness'],.124)
            m.feed(sh.inputs['Coat Weight'],.353)
            m.feed(sh.inputs['Coat Roughness'],.136)
        if cat==20:stamp('patina',.211,.144,.00019)
        if cat in (25,26,27,28,31,32):
            from campus.finishes import tactile
            tactile(m,sh,key,c,cat,pos)
        if cat==24:
            m.feed(sh.inputs['Coat Weight'],.831)
            m.feed(sh.inputs['Coat Roughness'],.065)
        if cat==22:
            m.bump(m.noise(pos,453),.00069,.65)
            m.feed(sh.inputs['Sheen Weight'],.23)
        if cat==21:m.bump(m.noise(pos,226),.00042,.32)
        if cat==4:stamp(texture_name(key,cat),.28,.47,.00054)
        if cat==5:stamp(texture_name(key,cat),.59,.42,.00118)
        if cat==17:stamp('deck',.752,.63,.00174)
        if cat==6 and key not in ('drycrumb','humus','mulch','perlite'):m.bump(m.noise(pos,136),.00053,.43)
        if cat==7:stamp(texture_name(key,cat),.33,.71 if key=='asphalt' else .22,.014)
        if cat==8:
            stamp(texture_name(key,cat),.42,.64,.046)
            amp=m.remap(m.noise(pos,.147,6),.25,.75,.586,1.316)
            before=sh.inputs[0].links[0].from_socket
            m.feed(sh.inputs[0],m.vec('SCALE',before,amp))
        if cat==9:stamp('bark',.61,.71,.022)
        if cat==10:
            stamp('patina',.36,.28,.00139)
            xy=m.node('SeparateXYZ');m.feed(xy.inputs[0],pos)
            seams=[m.val("LESS_THAN",m.val("FRACT",m.val("MULTIPLY",xy.outputs[j],freq)),.006) for j,freq in enumerate((.83,1.24))]
            before=sh.inputs[0].links[0].from_socket
            ab=m.val("MAXIMUM",*seams)
            m.feed(sh.inputs[0],m.vec('SCALE',before,m.val('MULTIPLY_ADD',ab,-.576,1.)))
            m.bump(ab,-.0034,.431)
        if cat==11:
            wave=m.noise(m.vec('MULTIPLY',pos,(1.93,6.13,2)),1.59,3)
            m.bump(wave,.033,.58)
            m.feed(sh.inputs['IOR'],1.334);m.feed(sh.inputs['Coat Weight'],.46)
            m.feed(sh.inputs['Coat Roughness'],.067)
        if cat==3:m.feed(sh.inputs['Coat Weight'],.473)
        if cat==12:
            m.feed(sh.inputs[0],m.vec('SCALE',c,m.remap(m.noise(pos,14,4),.18,.79,.52,1.568)))
            m.bump(m.noise(pos,43,2),.0054,.67)
        m.layout()

def unitmesh(n):
    if not n:
        return [(x,y,z) for z in (-.5,.5) for x,y in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],[
            [0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
    return [(.5*cos(i*2*pi/n),.5*sin(i*2*pi/n),z) for z in (-.5,.5) for i in range(n)],[
        list(range(n))[::-1],list(range(n,n*2))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]

def make(b,batch,name):
    import bmesh
    from mathutils import Euler
    from portico import kit as k
    v=[];f=[];idx=[];mat={};shapes={};uvs=[]
    def add(m,pts,faces,uv=None):
        i=len(v);v.extend(pts)
        idx.extend([mat.setdefault(m,len(mat))]*len(faces))
        for a in faces:
            if uv is not None:uvs.append((len(f),[uv[j] for j in a]))
            f.append(tuple(j+i for j in a))
    rounded=[]
    for row,p in enumerate(batch['parts']):
        m,x,y,z,w,d,h=p[:7];a,rx,ry,n,r=p[7:] or [0]*5
        if str(row) in batch.get('round',{}):
            va,fa,no=batch['round'][str(row)]
            rounded.append((len(v),len(f),len(fa),no))
            add(m,va,fa)
            continue
        if n not in shapes:shapes[n]=unitmesh(n)
        va,fa=shapes[n]
        if rx or ry or a:
            from mathutils import Vector
            R=Euler((rx,ry,a)).to_matrix()
            pts=[tuple((R@Vector((i*w,j*d,l*h)))+Vector((x,y,z))) for i,j,l in va]
        else:pts=[(x+w*i,y+d*j,z+h*l) for i,j,l in va]
        add(m,pts,fa)
    smooth=[]
    for p in batch['surface']:
        first=len(f);add(*p)
        if p[0] in ('porcelain','glaze','oldwalnut','claypot','pothos'):smooth.append(range(first,len(f)))
    if not v:return
    data=b.data.meshes.new(name)
    data.from_pydata(v,[],f)
    for key in mat:data.materials.append(k.M[key])
    data.polygons.foreach_set('material_index',idx)
    if rounded:
        normals=[(0,0,0)]*len(v)
        for i,j,n,no in rounded:
            normals[i:i+len(no)]=no
            for k0 in range(j,j+n):data.polygons[k0].use_smooth=True
        # Never interpolate a box face from its corners. A flat pane and a
        # curved moulding share one mesh, but only the latter has radial normals.
        data.update()
        ln=[(0.,0.,0.)]*len(data.loops)
        for poly in data.polygons:
            normal=tuple(poly.normal)
            for li in poly.loop_indices:
                ln[li]=normals[data.loops[li].vertex_index] if poly.use_smooth else normal
        for series in smooth:
            for i in series:
                for li in data.polygons[i].loop_indices:ln[li]=(0.,0.,0.)
        data.normals_split_custom_set(ln)
    for series in smooth:
        for i in series:data.polygons[i].use_smooth=True
    if uvs:
        layer=data.uv_layers.new(name='UVMap')
        for j,verts in uvs:
            for li,co in zip(data.polygons[j].loop_indices,verts):layer.data[li].uv=co
    data.update()
    return data
def link(b,name,mesh,p):
    from portico import kit as k
    ob=k.instance('实例 · '+name,mesh,p[1:4],rot=(0,0,p[4]))
    ob.scale=p[5:8]
    if name in ('弧壳椅1','弧壳椅2'):
        slot=ob.material_slots[mesh.materials.find(k.M['deepblue'].name)]
        slot.link='OBJECT'
        slot.material=k.M['crimson' if name=='弧壳椅1' else 'bottlecloth']
    if name.startswith('密架白'):
        for source in ['oak','linen','paint','anod']:
            if source not in k.M:continue
            j=mesh.materials.find(k.M[source].name)
            if j<0:continue
            slot=ob.material_slots[j]
            slot.link='OBJECT';slot.material=k.M['eggshell']
    return ob
def build(b,opt):
    from mathutils import Vector
    from portico import kit as k, cameras, optics
    k.reset()
    sc=b.context.scene
    sc.name="九龙湖 • 李文正图书馆全馆"
    folder=Path(opt['asset_root']);data=json.loads(Path(opt['layout']).read_text(encoding='utf8'))
    if opt.get('load'):
        data['groups']={n:g for n,g in data['groups'].items() if any(n.startswith(k0) for k0 in opt['load'])}
        used={p[0] for g in data['groups'].values() for p in g['puts']}
        if used & {'弧壳椅1','弧壳椅2'}:used.add('弧壳椅0')
        used.update('密架'+n[-1] for n in list(used) if n.startswith('密架白'))
        data['lib']={n:g for n,g in data['lib'].items() if n in used}
    used_mat={p[0] for g in (*data['groups'].values(),*data['lib'].values()) for p in g['surface']+g['parts']}
    materials(b,{k:v for k,v in data['palette'].items() if k in used_mat},folder,opt)
    cameras.sky(folder,opt)
    meshes={}
    if data['info']['stage']!='shell':
        from campus import native
        from portico import material as m
        from campus import scans
        scans.expand(data,folder)
        native.planters(b,k,m,folder,{scans.PROPS[key][4] for g in data['lib'].values() for key in g.get('props',[])})
        meshes=native.botany(b,k,m,opt,data)
        native.studio_lights(k,sc,opt,data.get('spots',[]))
    for name,batch in data['lib'].items():
        if name in ('弧壳椅1','弧壳椅2'):
            meshes[name]=meshes['弧壳椅0'];continue
        if name.startswith('密架白'):
            meshes[name]=meshes['密架'+name[-1]];continue
        me=make(b,batch,name)
        if me:meshes[name]=me
    from campus.instances import distribute
    layout=distribute(b,k,meshes) if opt.get('plant_batches',True) else iter
    for name,batch in data['groups'].items():
        k.group(name)
        me=make(b,batch,name.split('/')[-1])
        if me:k.instance('实体 · '+name.split('/')[-1],me)
        for p in layout(batch['puts']):
            if p[0] in meshes:link(b,p[0],meshes[p[0]],p)
            elif data['info']['stage']!='shell':raise ValueError(p[0])
    k.group("90 摄影机")
    for i,(name,eye,target,fovy,mode) in enumerate(data['views']):
        cam=b.data.cameras.new(name)
        cam.lens=12/math.tan(math.radians(fovy*.5));cam.clip_start=.043;cam.clip_end=2200
        cam.passepartout_alpha=.96
        if name in ('青花与笔墨','书案与印石','展柜回望','展柜细读','框与画心','窗畔绿植','柜角与玻璃','绫边与铜扣','柜沿灯影','笔架和线装书'):
            cam.dof.use_dof=True
            cam.dof.focus_distance=(Vector(target)-Vector(eye)).length
            cam.dof.aperture_fstop={'青花与笔墨':3.8,'书案与印石':5.35,'展柜回望':6.3,'展柜细读':6.7,'框与画心':4.8,'窗畔绿植':4.6,'柜角与玻璃':6.1,'绫边与铜扣':5.33,'柜沿灯影':5.74,'笔架和线装书':5.92}[name]
            cam.dof.aperture_blades=9
        ob=k.instance(name,cam,eye,rot=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y'))
        if ob.name!=name:raise ValueError('机位名称冲突 '+name)
        if name==opt.get('main','南广场') or not i:sc.camera=ob
    sc['坐标']='米制。南门二层门槛中心线为 Z=0，北门一层与室外广场 Z=-5.56，正 Y 指向北门。'
    sc['建模依据']='馆方现场照片、校方航拍、2024 年 SEU交通 720 全景、馆舍说明、OpenStreetMap 轮廓。室内布置与非公开细节包含推定。临展画面按题材再创作。'
    sc['分区']=opt.get('zone','full')
    sc['周边地理数据']='© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright'
    sc.render.resolution_x=1920;sc.render.resolution_y=1280
    if opt.get('optics',True):
        if opt.get('zone') in ('gallery','fifth'):
            opt.update(filter_width=1.102,dispersion=.00037,bloom=.039)
            sc.cycles.blur_glossy=.036
        optics.setup(opt)
        if opt.get('zone') in ('full','outside'):
            from campus.native import atmosphere
            atmosphere(sc)
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.clip_end=2400
            space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'

