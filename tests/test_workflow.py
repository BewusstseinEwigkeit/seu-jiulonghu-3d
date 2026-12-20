import unittest, json
from pathlib import Path
from pipeline import frames as F, resources as R, history

cfg=F.read(Path(__file__).resolve().parents[1]/"settings.json")
hw=dict(available_gib=12,state_free_gib=25,gpu=dict(free_mib=5500))

class Safety(unittest.TestCase):
    def test_only_one_job(self):
        with R.exclusive():
            with self.assertRaises(RuntimeError):
                with R.exclusive():pass

    def test_budget(self):
        self.assertFalse(R.budget(hw,cfg,backend="OPTIX")["errors"])
        for key,value in [("available_gib",5.5),("state_free_gib",9),("gpu",dict(free_mib=3200))]:
            self.assertTrue(R.budget({**hw,key:value},cfg,backend="OPTIX")["errors"])
        self.assertTrue(R.budget(hw,cfg,frame_bytes=4000*4000*4,frames=2000)["errors"])
        self.assertTrue(R.budget(hw,cfg,{"peak_rss_mib":8000})["errors"])
        self.assertTrue(R.budget(hw,cfg,{"card_delta_mib":4000},backend="OPTIX")["errors"])
        self.assertFalse(R.budget({**hw,"gpu":None},cfg,backend="CPU")["errors"])

    def test_full_frame_memory(self):
        m=dict(unique_triangles=662684,mesh_placements=9042,texture_mib=332,objects=9127)
        for w,h,peak in [(1440,960,3153.6),(2400,1600,5168.1),(1680,2240,5313.6)]:
            b=R.budget(hw,cfg,backend="OPTIX",frame_bytes=w*h*4,frames=1,metrics=m)
            self.assertGreater(b["estimated_process_gib"]*1024,peak)
            self.assertFalse(b["errors"])
        # With only nine GiB available a full-size launch must now stop even on a fresh machine.
        args=dict(metrics=m,frames=1,backend="OPTIX")
        low={**hw,"available_gib":9}
        self.assertTrue(R.budget(low,cfg,frame_bytes=2400*1600*4,**args)["errors"])
        self.assertFalse(R.budget(low,cfg,frame_bytes=960*640*4,**args)["errors"])

    def test_explicit_gpu_denoise(self):
        m=dict(unique_triangles=662684,mesh_placements=9042,texture_mib=332,objects=9127)
        args=dict(metrics=m,frames=1,backend="OPTIX",frame_bytes=2400*1600*4)
        stock=R.budget(hw,cfg,**args)
        fast=R.budget(hw,cfg,denoiser="OPTIX",**args)
        self.assertLess(fast["estimated_process_gib"],stock["estimated_process_gib"])
        self.assertGreater(fast["estimated_process_gib"]*1024,2522.7)
        self.assertGreater(fast["estimated_card_delta_mib"],2252)
        self.assertTrue(R.budget({**hw,"gpu":{"free_mib":4100}},cfg,denoiser="OPTIX",**args)["errors"])

    def test_frames(self):
        self.assertEqual(F.parse("1,5,3-5"),[1,3,4,5])
        for s in ["1,,4","-1","0-100000","2-1","5-",""]:
            with self.assertRaises(ValueError):F.parse(s)

    def test_cache(self):
        a=dict(blend_hash="a",dependencies=[dict(name="x",sha256="0")],version_hash="v")
        k=F.key(a,{"samples":16},"worker")
        for spec in [dict(blend_hash="b"),dict(dependencies=[dict(name="x",sha256="1")]),dict(version_hash="vv")]:
            self.assertNotEqual(k,F.key({**a,**spec},{"samples":16},"worker"))
        self.assertNotEqual(k,F.key(a,{"samples":8},"worker"))
        self.assertNotEqual(k,F.key(a,{"samples":16},"another"))

    def test_growth(self):
        diff,flags=history.compare(dict(meshes=11,texture_mib=16,load_s=.15,shared_meshes=88),
            dict(meshes=8,texture_mib=0,load_s=.06,shared_meshes=4),25)
        self.assertEqual(set(flags),{"meshes","texture_mib"})
        self.assertEqual(diff["meshes"]["percent"],37.5)
        self.assertIsNone(diff["texture_mib"]["percent"])

if __name__=="__main__":unittest.main()
