"""Real Blender acceptance test, wholly in a new local scratch directory."""
import argparse, json, os, subprocess, sys, time, uuid
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from pipeline import frames as F

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--device",default="OPTIX",choices=["CPU","OPTIX","CUDA"])
    args=parser.parse_args()
    work=(Path(os.getenv("STUDIO_STATE",ROOT/".runtime"))/"acceptance"/(time.strftime("%Y%m%d_%H%M%S")+"-"+uuid.uuid4().hex[:6])).resolve()
    work.mkdir(parents=True)
    env=dict(os.environ,STUDIO_STATE=str(work),PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1")
    print("测试目录",work,flush=True)
    trace={}
    def run(label,*arg,fail=False):
        p=subprocess.run([sys.executable,"studio.py","--json",*map(str,arg)],cwd=ROOT,env=env,
                         creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),capture_output=True,encoding="utf8")
        if not p.stdout:raise AssertionError(p.stderr)
        d=json.loads(p.stdout)
        print(label, d.get("job"), d.get("errors"),flush=True)
        if p.returncode!=(2 if fail else 0):raise AssertionError(str(d)[:1800])
        trace[label]=d.get("job")
        return d
    envinfo=run("environment","env")
    if args.device!="CPU":assert envinfo["devices"][args.device]
    target=work/"回归场.blend"
    flags=["--device",args.device,"--samples","12"]
    options=work/"input.json"
    F.write(options,{"unique":True})
    ref=run("independent","build","modules/sample.py",target,"--options",options)
    assert ref["metrics"]["duplicate_meshes"]==191
    a=run("image_a","render",target,*flags)
    opt=run("shared","build","modules/sample.py",target)
    assert opt["rollback"]==ref["blend_hash"] and (work/"versions"/(opt["rollback"]+".blend")).is_file()
    assert opt["metrics"]["linked_reuses"]==191 and opt["delta"]["meshes"]["delta"]==-191
    assert opt["metrics"]["placed_triangles"]==ref["metrics"]["placed_triangles"]
    reused=run("reuse","build","modules/sample.py",target)
    assert reused["build_reused"] and reused["blend_hash"]==opt["blend_hash"]
    b=run("image_b","render",target,*flags)
    folder=Path(b["plan"]["cache"])
    with Image.open(Path(a["plan"]["cache"])/"000001.png") as ia, Image.open(folder/"000001.png") as ib:
        assert ia.size==ib.size==(800,450) and sum(ImageStat.Stat(ib).stddev)>25
        stat=ImageStat.Stat(ImageChops.difference(ia,ib))
        assert max(stat.mean)<1.0 and max(stat.rms)<4
        delta=dict(mean=stat.mean,rms=stat.rms,extrema=stat.extrema)
    batch=run("partial","render",target,"--frames","1-4",*flags)
    assert batch["plan"]["todo"]==[2,3,4]
    (folder/"000002.png").replace(work/"preserved_2.png")
    bad=folder/"000003.png"
    bad.replace(work/"preserved_3.png")
    bad.write_bytes((work/"preserved_3.png").read_bytes()[:85])
    v=run("verify_failure","verify",target,"--frames","1-4",*flags,fail=True)
    assert v["plan"]["missing"]==[2] and v["plan"]["damaged"]==[3]
    assert F.read(work/"jobs"/v["job"]/"report.json")["errors"]==v["errors"]
    fixed=run("repair","render",target,"--frames","1-4",*flags)
    assert [r["frame"] for r in fixed["renders"]]==[2,3] and fixed["after"]["ok"]==[1,2,3,4]
    skipped=run("reuse_frames","render",target,"--frames","1-4",*flags)
    assert skipped["plan"]["todo"]==[] and not skipped["renders"]
    assert skipped["plan"]["budget"]["estimated_process_gib"]==0
    again=run("redo","render",target,"--frames","1-4","--redo","4",*flags)
    assert [x["frame"] for x in again["renders"]]==[4]
    guarded=run("approval","render",target,"--frames","1-4","--samples","17","--device",args.device,fail=True)
    assert guarded["plan"]["production"] and not guarded.get("renders") and "确认" in guarded["errors"][0]
    assert F.read(work/"jobs"/guarded["job"]/"report.json")["errors"]==guarded["errors"]
    invalid=run("invalid","build","tests/invalid_fixture.py",target,fail=True)
    assert F.file_id(target)==opt["blend_hash"] and any("有效渲染相机" in x for x in invalid["errors"])
    assert any("no_such_asset" in x for x in invalid["errors"])
    assert invalid["metrics"]["max_texture_edge"]==512 and invalid["uncached"] and invalid["costly"]
    manifest=work/"link.json"
    F.write(manifest,{"camera":"试拍","load_zones":["A"],"parts":[
        {"file":target.name,"collection":"试验单元","zone":"A"},
        {"file":"offline_unused.blend","collection":"试验单元","zone":"B"}]})
    linked=run("zone","build","modules/assemble.py",work/"装配.blend","--options",manifest)
    assert linked["metrics"]["external_files"]==1 and linked["dependencies"][0]["sha256"]==opt["blend_hash"]
    assert linked["metrics"]["placed_triangles"]==opt["metrics"]["placed_triangles"]
    target.replace(work/"移出的源件.blend")
    broken=run("link_failure","check",work/"装配.blend",fail=True)
    assert broken.get("errors")
    (work/"移出的源件.blend").replace(target)
    ok=run("restored","check",work/"装配.blend")
    assert ok["dependencies"]==linked["dependencies"]
    if args.device=="OPTIX":
        fast=run("optix_denoise","render",target,"--denoiser","OPTIX",*flags)
        assert fast["plan"]["key"]!=b["plan"]["key"]
        assert fast["renders"][0]["denoiser"]=="OPTIX" and fast["after"]["ok"]==[1]
        with Image.open(Path(fast["plan"]["cache"])/"000001.png") as shot:
            assert sum(ImageStat.Stat(shot).stddev)>25
        banned=run("denoiser_device","plan",target,"--denoiser","OPTIX","--device","CPU",fail=True)
        assert "OptiX" in banned["errors"][0]
    alternate=work/"多机位.blend"
    two=run("multiview","build","tests/camera_fixture.py",alternate,"--input","modules/sample.py")
    assert len(two["scenes"])==2 and sorted(s["camera"] for s in two["scenes"])==sorted(["上方","试拍"])
    small=["--device",args.device,"--samples","6","--width","304","--height","226"]
    scene=run("by_scene","render",alternate,"--scene-name","另一视图",*small)
    override=run("by_camera","render",alternate,"--camera","上方",*small)
    assert scene["active_scene"]=="另一视图" and override["active_scene"]!="另一视图"
    assert scene["renders"][0]["camera"]==override["renders"][0]["camera"]=="上方"
    with Image.open(Path(scene["plan"]["cache"])/"000001.png") as ia,Image.open(Path(override["plan"]["cache"])/"000001.png") as ib:
        assert sum(ImageStat.Stat(ia).stddev)>25
        pair=ImageStat.Stat(ImageChops.difference(ia,ib))
        assert max(pair.mean)<1 and max(pair.rms)<4
        camera_delta=dict(mean=pair.mean,rms=pair.rms,extrema=pair.extrema)
    missing=run("missing_scene","check",alternate,"--scene-name","无此场景",fail=True)
    assert "指定场景不存在" in missing["errors"][0]
    F.write(work/"verified.json",dict(passed=list(trace),jobs=trace,image_delta=delta,camera_delta=camera_delta,device=args.device,
                                     scene=str(target),image=str(folder/"000001.png")))
    print("验收通过",len(trace),work/"verified.json",flush=True)
if __name__=="__main__":main()
