"""Decode the published stills and verify the two Blender files against the local receipt."""
from pathlib import Path
import sys
from PIL import Image,ImageStat
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from pipeline.frames import read,file_id

def main():
    receipt=read(ROOT/"验收"/"实测.json")
    if not receipt:raise RuntimeError("缺少实测清单")
    seen=set()
    for item in receipt["artifacts"]:
        p=(ROOT/item["relative"]).resolve()
        if ROOT.parent not in p.parents or p in seen:raise ValueError("无效的清单路径")
        seen.add(p)
        if not p.is_file() or p.stat().st_size!=item["bytes"] or file_id(p)!=item["sha256"]:
            raise RuntimeError("缺失或与已验版本不同 "+p.name)
        if p.suffix==".png":
            with Image.open(p) as im:
                if list(im.size)!=item["size"] or im.format!="PNG":raise RuntimeError("规格改变 "+p.name)
                im.verify()
            with Image.open(p) as im:
                im.load()
                if sum(ImageStat.Stat(im).stddev)<10:raise RuntimeError("画面异常 "+p.name)
        print("通过",p.name)
    if len(receipt["stills"])!=len(seen)-3:raise RuntimeError("静帧数量与清单不一致")
    for shot in receipt["stills"]:
        if shot["blend_sha256"]!=receipt["blend_sha256"]:raise RuntimeError("静帧工程版本混用")
        target=(ROOT.parent/("李文正图书馆·"+shot["name"]+".png")).resolve()
        if target not in seen or file_id(target)!=shot["sha256"]:raise RuntimeError("输出未匹配渲染记录 "+target.name)
    print("全部一致",len(seen))
if __name__=="__main__":main()
