"""Rebuild only. The delivered .blend itself already contains these materials and meshes."""
from pathlib import Path
import json, os, sys, shutil, uuid
from urllib.request import Request,urlopen
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from pipeline.frames import file_id,read
from pipeline.resources import exclusive,free

def ensure(folder,fetch=False,manifest=None):
    items=read(manifest or HERE/"CC0.json")
    folder=folder.resolve()
    plan=[]
    for item in items:
        path=(folder/item["name"]).resolve()
        if folder not in path.parents or not item["url"].startswith("https://dl.polyhaven.org/file/ph-assets/"):
            raise ValueError("资源清单的来源或路径不合法")
        if not path.is_file() or path.stat().st_size!=item["size"] or file_id(path)!=item["sha256"]:plan.append((path,item))
    if plan and not fetch:raise RuntimeError(f"有 {len(plan)} 份建模输入缺失或改变。重建时先用 assets/fetch.py 恢复，打开成品无需下载")
    if free(folder)<read(ROOT/"settings.json")["reserve_disk_gib"]+sum(r["size"] for _,r in plan)/2**30:
        raise RuntimeError("资源盘预留空间不足")
    for path,item in plan:
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix("."+uuid.uuid4().hex+".partial")
        req=Request(item["url"],headers={"User-Agent":"SEU-3D/1.0 educational study"})
        with urlopen(req,timeout=65) as src, tmp.open("xb") as out:shutil.copyfileobj(src,out)
        if file_id(tmp)!=item["sha256"]:raise RuntimeError("上游文件和已验版本不一致，保留原文件 "+path.name)
        if path.exists():os.replace(path,path.with_name(path.name+"."+uuid.uuid4().hex+".bak"))
        os.replace(tmp,path)
    return len(plan)
if __name__=="__main__":
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"CC0"
    with exclusive():
        print("已补齐资源数",ensure(dest,True))
        ensure(dest)
        print("素材已核验",dest)
