"""Regression checks on actual interior geometry and the released lighting data."""
from pathlib import Path
from collections import Counter
import gzip,hashlib,math,os,json,sys,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from modules.campus import model,brushroom,mounts,scans
from viewer import transfer

class Gallery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model.reset()
        brushroom.gallery()
        mounts.soil()
        cls.pieces=model.world['lib']
        cls.row=model.world['groups']['25 馆舍/A504 双排挂画和展柜']
    def test_carcass(self):
        uses=[p for p in self.row['puts'] if p[0]=='斜面展柜本体']
        self.assertEqual(len(uses),4)
        self.assertTrue(np.allclose(np.diff([p[1] for p in uses]),2.572))
        for i,p in enumerate(uses):
            insert='斜面展柜册页'+str(i)
            self.assertIn([insert]+p[1:],self.row['puts'])
            self.assertEqual([s[0] for s in self.pieces[insert]['signs'][::2]],
               [brushroom.TITLES[j] for row in brushroom.CABINETS[i] for j in row])
        for side in (0,1):
            self.assertEqual(len({i for a in brushroom.CABINETS for i in a[side]}),20)
    def test_glass(self):
        sheets=self.pieces['斜面展柜本体']['surface']
        self.assertEqual(len(sheets),6)
        sloped=0
        for mat,points,faces in sheets:
            self.assertEqual(mat,'museumglass')
            edges=Counter((i,j) for f in faces for i,j in zip(f,f[1:]+f[:1]))
            for (i,j),n in edges.items():
                self.assertTrue(i!=j and n==edges[j,i]==1,'开口或翻面')
            v=np.array(points)
            def normal(f):
                a,b,c=v[f[:3]]
                r=np.cross(b-a,c-a)
                return r/np.linalg.norm(r)
            for f in faces:
                self.assertGreater(np.dot(normal(f),v[f].mean(0)-v.mean(0)),0)
            n=normal(faces[1])
            self.assertTrue(np.allclose(n,-normal(faces[0]),atol=.0001))
            self.assertAlmostEqual(float(np.ptp(v@n)),.008,delta=.00002)
            if len(points)>8:
                sloped+=1
                self.assertAlmostEqual(n[2],math.cos(.593),delta=.0001)
                self.assertGreater(len(faces),6)
        self.assertEqual(sloped,2)
    def test_mounted_pages(self):
        for j in range(4):
            art=[p for p in self.pieces['斜面展柜册页'+str(j)]['surface'] if p[0] in ('album','figures','leaves')]
            self.assertEqual(len(art),50)
            for i in range(0,len(art),5):
                key,pts,f,uv=art[i]
                self.assertEqual(len(pts),4)
                for idx,(same,verts,faces,tex) in enumerate(art[i+1:i+5]):
                    self.assertEqual(key,same)
                    self.assertEqual(len(verts),len(tex))
                    self.assertEqual(verts[0],pts[idx])
                    self.assertEqual(verts[-2],pts[(idx+1)%4])
                    self.assertEqual(tex[0],uv[idx])
                    self.assertTrue((np.array(tex)>=0).all() and (np.array(tex)<=1).all())
                    self.assertGreater(len(faces),8)
    def test_soil(self):
        pot=self.pieces['展室盆托']
        skin=max((a for a in pot['surface'] if a[0]=='humus'),key=lambda a:len(a[1]))
        self.assertGreater(np.ptp(np.array(skin[1])[:,2]),.013)
        self.assertTrue({'humus','earthenware','perlite','drycrumb'}.issubset({g[0] for g in pot['surface']}))
    def test_leaves(self):
        folder=Path(os.getenv('STUDIO_ASSETS',ROOT/'assets/CC0'))
        name,i,scale,z,_=scans.PROPS['蕨']
        if not (folder/(name+'_1k.gltf')).is_file():self.skipTest('仅装有打包工程')
        src,ix=scans.geometry(folder,name,i,scale,z)
        result,indices=scans.raw(folder,'蕨')
        self.assertTrue(np.array_equal(indices,ix))
        tile=np.floor(result[:,6]).astype(int)
        self.assertEqual(set(tile),set(range(22)))
        self.assertTrue((np.ptp(tile[indices.reshape(-1,3)],axis=1)==0).all())
        self.assertTrue(np.isfinite(result).all())
        self.assertTrue(np.allclose(src[tile==0,:3],result[tile==0,:3]))
        change=np.linalg.norm(src[:,:3]-result[:,:3],axis=1)
        for t in range(1,22):
            self.assertAlmostEqual(float(min(change[tile==t])),0,delta=.00001)
        self.assertGreater(float(change.max()),.02)
    def test_baked_ends(self):
        folder=ROOT/'assets/展室光照'
        meta=json.loads((folder/'light.json').read_text('utf8'))
        self.assertEqual((meta['edge'],meta['samples']),(transfer.EDGE,transfer.SAMPLES))
        data=(folder/'light.gz').read_bytes()
        self.assertEqual(meta['sha256'],hashlib.sha256(data).hexdigest())
        edge=meta['edge']
        raw=np.frombuffer(gzip.decompress(data),'u1').reshape(edge,edge,4)
        bank='@斜面展柜本体'
        x0,dx,copies,gutter=meta['banks'][bank]
        self.assertTrue(np.allclose([p[1] for p in self.row['puts'] if p[0]==bank[1:]],x0+dx*np.arange(copies)))
        self.assertEqual(copies,4)
        def power(i):
            name=bank+('#'+str(i) if i else '')
            cells=[]
            for n,(x,y,w,h,t) in meta['layout'][name].items():
                base=meta['layout'][bank][n]
                self.assertEqual([x-i*(w+gutter),y,w,h,t],base)
                tile=raw[y:y+h,x:x+w,:3]
                self.assertEqual(tile.shape[:2],(h,w))
                if w*h>=440:cells.append(float(np.mean((tile/255.)**3)*12))
            return np.array(cells)
        west,middle,inner,east=map(power,range(4))
        for end in (west,east):
            self.assertTrue(((middle<.006)&(inner<.006)&(end>.025)).any(),'展柜端板仍然采到内部阴影')

if __name__=='__main__':unittest.main()
