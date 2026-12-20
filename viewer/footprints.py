"""Diffuse contact for the five horizontal floor plates.

Integrate the silhouettes of actual table tops, chairs, plinths and legs over four
height bands in world space. Rendering a different camera never invalidates this map.
"""
from pathlib import Path
import hashlib, json, gzip, math, os
import cv2, numpy as np

W,H=3072,1536
S=W/200
T=48.28
def silhouettes(part,level):
    key,x,y,z,w,d,h=part[:7]
    a,rx,ry=(part[7:10]+[0.,0.,0.])[:3]
    z-=level
    if min(w,d)>.65 and h<.08 and z<.151:return
    if z+h*.5<-.028 or z-h*.5>1.82:return
    # Rotate about X, then Y then Z, just as in the two renderers.
    sr,cr=math.sin(rx),math.cos(rx);st,ct=math.sin(ry),math.cos(ry)
    sa,ca=math.sin(a),math.cos(a)
    halfh=.5*(w*abs(st)+abs(ct)*(abs(cr)*h+abs(sr)*d))
    if z-halfh>1.82 or z+halfh<.02:return
    if w*d>30 and h<.24:return
    z0=max(z-halfh,.018)
    for k,(lo,hi) in enumerate(((0,.152),(.152,.554),(.554,1.026),(1.026,1.82))):
        if z0>hi or z+halfh<lo:continue
        # Use the cross-section nearest the receiving plane for angled supports.
        f=max(-h*.5,min(h*.5,(lo-z)/max(.02,cr*ct)))
        if cr*ct<.02:f=0
        bx=ct*w*.5;by=cr*d*.5
        border=.013
        bx=max(.012,bx)+border;by=max(.012,by)+border
        dx=f*cr*st;dy=-f*sr
        if cr*ct<.46:
            bx+=.45*abs(st)*h;by+=.45*abs(sr)*h
        u=(x+ca*dx-sa*dy+100.)*S-.5;v=(y+ca*dy+sa*dx-T+50.)*S-.5
        quad=[(round((u+(ca*i-sa*j)*S)*16),round((v+(sa*i+ca*j)*S)*16))
              for i,j in [(-bx,-by),(bx,-by),(bx,by),(-bx,by)]]
        yield k,quad

def trace(data):
    levels=[item[0] for item in data['levels']]
    parts=[[] for _ in levels]
    palette=data['palette']
    def add(p):
        key,x,y,z,w,d,h=p[:7]
        if abs(x)>99 or abs(T-y)>50 or palette[key][4] in (2,11,14,18):return
        if (z+h*.5)<levels[0]+.017:return
        for j,f in enumerate(levels):
            if f+.012<z+h*.5 and z-h*.5<f+1.82:parts[j].append(p)
    for name,g in data['groups'].items():
        if not name.startswith(('2','05 ','06 ','04 ','03 ','02 ','01 ')):continue
        for p in g['parts']:add(p)
        for key,x,y,z,a,sx,sy,sz in g['puts']:
            ob=data['lib'].get(key)
            if not ob or not name.startswith('2'):continue
            ca,sa=math.cos(a),math.sin(a)
            if key.startswith('密架') or key.startswith('学习书柜'):
                add(['oak',x,y,z+.94,(2.638 if key.startswith('密架') else 1.)*sx,
                     (.561 if key.startswith('密架') else .378)*sy,1.88,a])
                continue
            for p in ob['parts']:
                m,u,v,t,w,d,h=p[:7]
                if t-h*.5>1.36 or (m.startswith('book') and w<.12):continue
                b=p[7] if len(p)>7 else 0
                add([m,x+ca*u*sx-sa*v*sy,y+sa*u*sx+ca*v*sy,z+t*sz,w*sx,d*sy,h*sz,a+b,*p[8:]])
    for j,group in enumerate(parts):
        masks=np.zeros((4,H,W),np.uint8)
        for p in group:
            for k,quad in silhouettes(p,levels[j]):
                cv2.fillConvexPoly(masks[k],np.array(quad,np.int32),236,cv2.LINE_AA,shift=4)
        soft=np.zeros((H,W),np.float32)
        for k,(sigma,weight) in enumerate(((.055,.47),(.174,.284),(.312,.313),(.773,.189))):
            f=1 if k<2 else 2 if k==2 else 4
            m=masks[k] if f==1 else cv2.resize(masks[k],(W//f,H//f),interpolation=cv2.INTER_AREA)
            ao=cv2.GaussianBlur(m,(0,0),sigma*S/f)
            soft+=weight*(ao if f==1 else cv2.resize(ao,(W,H),interpolation=cv2.INTER_LINEAR))
        yield np.uint8(np.clip(soft,0,212)).tobytes()

def site(data):
    """One metre-referenced contact field split over two extra layers.
    Use the actual ground supports, hedge masses and the extent of the tree scans.
    The broad ambient term is separate from the live directional shadow maps.
    """
    elevation=-5.56
    k=W/360
    def pixel(x,y):
        return round((x+180)*k-.5),round((y+172)*k-.5)
    sole=np.zeros((W,W),np.uint8)
    bulk=np.zeros_like(sole)
    shrubs=np.zeros_like(sole)
    crown=np.zeros_like(sole)
    def box(mask,x,y,w,d,a,val):
        pt=(float(x+180)*k-.5,float(y+172)*k-.5)
        quad=cv2.boxPoints((pt,(max(.74,w*k),max(.74,d*k)),math.degrees(a)))
        cv2.fillConvexPoly(mask,np.rint(quad*8).astype(np.int32),val,cv2.LINE_AA,shift=3)
    for x,y,z,w,d,h,a in data['collision']:
        if abs(x)>189 or abs(y-8)>183 or abs(z-elevation)>1.148:continue
        if h<.142 or max(w,d)>101 or min(w,d)<.024:continue
        if h>1.36:
            box(bulk,x,y,w,d,a,238)
        if w*d>14. and h<.43:continue
        box(sole,x,y,w,d,a,229)
    for key,g in data['groups'].items():
        if not key.startswith(('08 ','09 ','10 ','11 ','13 ','04 ')):continue
        for row in g['puts']:
            name,x,y,z,a,u,v,h=row
            if abs(x)>190 or abs(y-8)>190 or abs(z-elevation)>1.233:continue
            if name in ('乔木','园林木','近郊林','远林'):
                # The tree has an asymmetric crown; its centre is off the stem axis.
                cx=x+.15*u*math.cos(a)+.76*v*math.sin(a)
                cy=y+.15*u*math.sin(a)-.76*v*math.cos(a)
                cv2.ellipse(crown,pixel(cx,cy),(round(1.24*k*u),round(1.69*k*v)),math.degrees(a),0,360,218,-1,cv2.LINE_AA)
                cv2.circle(sole,pixel(x,y),max(1,round(k*.102*u)),255,-1,cv2.LINE_AA)
            elif name.startswith(('绿篱','灌木','花丛','地被','枝条')):
                r=(.426 if name.startswith(('绿篱','灌木')) else .095)*max(u,v)
                cv2.circle(shrubs,pixel(x,y),max(1,round(k*r)),216,-1,cv2.LINE_AA)
            elif name.startswith('单车'):box(shrubs,x,y,1.397,.428,a,176)
            elif name.startswith('长凳'):
                box(shrubs,x,y,1.921,.521,a,134)
                for t in [-.768,.768]:box(sole,x+t*math.cos(a),y+t*math.sin(a),.103,.426,a,234)
            elif name in ('步道灯','短柱','双桶','灯柱'):
                cv2.circle(sole,pixel(x,y),2 if name!='短柱' else 1,248,-1,cv2.LINE_AA)
    ao=np.zeros_like(sole,dtype='f')
    for img,sigma,amp,down in [(sole,.134,.511,1),(sole,.361,.203,1),(shrubs,.304,.263,1),
                               (shrubs,.914,.125,2),(bulk,1.09,.304,2),(bulk,2.764,.276,4),
                               (crown,1.223,.101,4),(crown,3.971,.157,8)]:
        m=img if down==1 else cv2.resize(img,(W//down,W//down),interpolation=cv2.INTER_AREA)
        m=cv2.GaussianBlur(m,(0,0),k*sigma/down)
        ao+=amp*(m if down==1 else cv2.resize(m,(W,W),interpolation=cv2.INTER_LINEAR))
    result=np.clip(ao,0,231).astype('u1')
    for half in (result[:H],result[H:]):yield half.tobytes()

def build(root):
    folder=root/'package';folder.mkdir(exist_ok=True)
    source=(root/'full.json').read_bytes()
    packed=folder/'contact.gz'
    name=folder/'contact.version'
    stamp=hashlib.sha256(source+Path(__file__).read_bytes()).hexdigest()
    if packed.is_file() and name.is_file() and name.read_text()==stamp:return packed
    cv2.setNumThreads(4)
    tmp=packed.with_suffix('.partial')
    with tmp.open('wb') as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=4,mtime=0) as archive:
        model=json.loads(source)
        for collection in (trace,site):
            for array in collection(model):archive.write(array)
    os.replace(tmp,packed);name.write_text(stamp)
    print('contact',round(packed.stat().st_size/2**20,3),'MiB')
    return packed

