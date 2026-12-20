"""A static 3D visibility and local-light field. Does not depend on a camera or a baked panorama."""
from pathlib import Path
import math,json,sys,time,gzip,hashlib
import numpy as np, cv2
PITCH=.40
ORIGIN=np.array([-112,-36,-7.2])
W,H,D=560,400,88
cv2.setNumThreads(4)
def build(root):
    f=root/'full.json'
    dst=root/'package';dst.mkdir(exist_ok=True)
    version=dst/'light.version'
    digest=hashlib.sha256(f.read_bytes()+Path(__file__).read_bytes()).hexdigest()
    if version.exists() and version.read_text()==digest and (dst/'light.gz').is_file():return
    model=json.loads(f.read_text(encoding='utf8'))
    blocks=np.zeros((D,H,W),np.uint8)
    lum=np.zeros_like(blocks)
    def idx(v,axis):return math.floor((v-ORIGIN[axis])/PITCH)
    def point(x,y,z):return idx(x,0),idx(y,1),idx(z,2)
    def limits(lo,hi,k,n):
        # Thin panes get a single partial cell. Thick pieces occupy cells whose centres they cover.
        a,b=idx(lo+.18,k),idx(hi-.18,k)
        if b<a:a=b=idx(.5*(lo+hi),k)
        return max(0,a),min(n,b+1)
    def volume(x,y,z,w,d,h,a=0,oc=252):
        if x< -115 or x>115 or y<-39 or y>127:return
        if abs(a)>.001:
            c,s=abs(math.cos(a)),abs(math.sin(a))
            if min(c,s)>.012 and max(w,d)>2.1:
                k=max(2,int(max(w,d)/.44))
                for i in range(k):
                    t=(i+.5)/k-.5;dx=t*(w if w>d else -d);dy=t*max(w,d)
                    if w>=d:volume(x+dx*math.cos(a),y+dy*math.sin(a),z,w/k,d,h,0,oc)
                    else:volume(x+dx*math.sin(a),y+dy*math.cos(a),z,w,d/k,h,0,oc)
                return
            w,d=w*c+d*s,d*c+w*s
        l,r=limits(x-w*.5,x+w*.5,0,W);u,v=limits(y-d*.5,y+d*.5,1,H);j,k=limits(z-h*.5,z+h*.5,2,D)
        if l>=r or u>=v or j>=k:return
        curr=blocks[j:k,u:v,l:r];np.maximum(curr,oc,out=curr)
    def surface(polys,z):
        target=blocks[idx(z,2)]
        for poly in polys:
            pts=[np.rint((np.array(r)-ORIGIN[:2])/PITCH-.5).astype(np.int32) for r in poly]
            cv2.fillPoly(target,pts,253)
    for z,region in model['levels']:
        surface(region,z-.203)
    roof=[[[[-65.6,-1.4],[65.6,-1.4],[65.6,97.84],[-65.6,97.84]],[[6.46,27.323],[6.46,69.221],[-6.46,69.221],[-6.46,27.323]],
            [[12.51,23.69],[44.62,23.69],[44.62,72.87],[12.51,72.87]],
            [[-12.51,23.69],[-44.62,23.69],[-44.62,72.87],[-12.51,72.87]]]]
    surface(roof,20.12)
    for s in [-1,1]:volume(78.98*s,48.28,14.825,33.86,32.38,.46)
    for key,g in model['groups'].items():
        if key.startswith('12 '):continue
        for p in g['parts']:
            name,x,y,z,w,d,h=p[:7]
            typ=model['palette'][name][4];a=p[7] if len(p)>7 else 0.
            if x< -113 or x>113 or y<-41 or y>124:continue
            if name in ['light','tube','guide','diffuser','cooltube','filament']:
                i,j,k=point(x,y,z-.25)
                if 0<=i<W and 0<=j<H and 0<=k<D:
                    strength={'guide':73,'filament':121,'diffuser':165,'cooltube':246}.get(name,232)
                    lead=a if w>d else a+math.pi*.5
                    dx=round(max(w,d)*math.cos(lead)*.5/PITCH)
                    dy=round(max(w,d)*math.sin(lead)*.5/PITCH)
                    cv2.line(lum[k],(i-dx,j-dy),(i+dx,j+dy),strength,max(1,round(min(w,d)/PITCH)))
            elif typ==2:
                if max(w,d)>.38 and h>.4:volume(x,y,z,w,d,h,a,27)
            elif w*d*h>.052 and max(w,d,h)>.173:
                if len(p)>8 and abs(p[8])>.115:continue
                volume(x,y,z,w,d,h,a,min(253,round(62+max(.0,min(w,d,h)-.04)*563)))
        for n,x,y,z,ang,s0,s1,s2 in g['puts']:
            if n.startswith('书桌'):
                volume(x,y,z+.74,2.1,1.3,.21,ang,214)
            if n.startswith('密架'):volume(x,y,z+1.08,2.68,.601,2.146,ang)
            if n.startswith('寄存'):volume(x,y,z+.97,1.76,.58,1.95,ang)
            if n in ['门禁','借还机']:volume(x,y,z+.58,.54,.66,1.16,ang,211)
            if n in ['乔木','园林木','远林']:
                volume(x,y,z+s2*2.76,2.61*s0,2.92*s1,2.17*s2,ang,42)
                volume(x,y,z+s2*1.34,.32,.32,2.79*s2,0,164)
    # Directional sweeps, with fractional-cell offsets averaged by their phase.
    trans=np.empty_like(blocks);np.subtract(255,blocks,out=trans)
    sky=np.zeros((D,H,W),np.float32)
    turns=28
    for j in range(turns):
        a=j*2.399963;alt=(j+.5)/turns*.91+.067
        length=math.sqrt(1-alt*alt)/alt
        du=math.cos(a)*length;dv=math.sin(a)*length
        acc=np.full((H,W),255,np.uint8)
        for k in range(D-1,-1,-1):
            dx=round(du*(k+1))-round(du*k);dy=round(dv*(k+1))-round(dv*k)
            u0=max(0,-dx);u1=min(W,W-dx);v0=max(0,-dy);v1=min(H,H-dy)
            buf=np.full((H,W),255,np.uint8)
            buf[v0:v1,u0:u1]=acc[v0+dy:v1+dy,u0+dx:u1+dx]
            sky[k]+=buf
            cv2.multiply(buf,trans[k],acc,1./255.)
    result=np.empty((D,H,W,4),np.uint8)
    out=result[:,:,:,0]
    for j in range(D):
        out[j]=cv2.GaussianBlur(sky[j]/turns,(5,5),.884)
    del sky
    panel=np.zeros((H,W),np.float32)
    for j in range(D-1,-1,-1):
        np.multiply(panel,trans[j],out=panel);panel*=.938/255.
        panel+=lum[j]*.146
        panel=cv2.GaussianBlur(panel,(7,7),1.246)
        result[j,:,:,1]=np.minimum(255,np.sqrt(panel)*137)
    for c,sz in [(2,5),(3,11)]:
        tmp=np.zeros_like(blocks)
        for j in range(D):cv2.blur(blocks[j],(sz,sz),tmp[j])
        for j in range(D):
            result[j,:,:,c]=np.mean(tmp[max(0,j-sz//2):min(D,j+1+sz//2)],axis=0)
    # Quantise light coefficients before lossless compression for a fast local cold start.
    result&=np.array([252,248,248,248],np.uint8)
    with gzip.GzipFile(filename=str(dst/'light.gz'),mode='wb',compresslevel=4,mtime=0) as f:
        for i in range(D):f.write(result[i].tobytes())
    version.write_text(digest)
    print('irradiance',round((dst/'light.gz').stat().st_size/2**20,3),'MiB')
if __name__=='__main__':build(Path(sys.argv[1]))

