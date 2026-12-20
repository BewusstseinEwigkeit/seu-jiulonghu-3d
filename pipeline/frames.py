"""Content-addressed PNG frames. Publish only complete decodable pixels and their checksum."""
import hashlib, json, os, re, time, uuid
from pathlib import Path
from PIL import Image

def file_id(path):
    with open(path,"rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def uid(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def read(path,default=None):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else default

def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix("."+uuid.uuid4().hex+".tmp")
    temp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf8")
    os.replace(temp,path)

def parse(text):
    frames=set()
    for spec in text.split(","):
        match=re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*",spec)
        if not match:raise ValueError("帧号用 1 或 1,3-5 表示")
        a=int(match[1]);b=int(match[2] or a)
        if a<0 or b<a or b>1048574 or b-a>99999:raise ValueError("帧区间无效或过长，请拆成小段")
        frames.update(range(a,b+1))
        if len(frames)>100000:raise ValueError("单段超出十万帧，请拆分")
    return sorted(frames)

def key(info,options,worker_id):
    return uid([info["blend_hash"],info["dependencies"],info["version_hash"],worker_id,options])

def validate(path,meta,options):
    if not path.is_file() or not meta or path.stat().st_size!=meta["size"]:return False
    if file_id(path)!=meta["sha256"]:return False
    try:
        with Image.open(path) as image:
            if image.format!="PNG" or image.size!=(options["width"],options["height"]):return False
            image.verify()
        with Image.open(path) as image:image.load()
        return True
    except (ValueError,OSError,SyntaxError,Image.DecompressionBombError):return False

def scan(folder,todo,options):
    groups={"ok":[],"missing":[],"damaged":[]}
    for frame in todo:
        path=folder/f"{frame:06}.png"
        try:
            ref=read(path.with_suffix(".json"))
            if not path.is_file():status="missing"
            elif ref and ref["frame"]==frame and ref["key"]==folder.name and validate(path,ref,options):status="ok"
            else:status="damaged"
        except (KeyError,TypeError,OSError,ValueError):status="damaged"
        groups[status].append(frame)
    return groups

def promote(stage,folder,items,options):
    folder.mkdir(parents=True,exist_ok=True)
    for item in items:
        frame=item["frame"]
        src=stage/f"{frame:06}.png"
        dst=folder/src.name
        if not validate(src,item,options):raise RuntimeError("第 %d 帧解码或摘要失败，保留原帧"%frame)
        for old in [dst,dst.with_suffix(".json")]:
            if old.exists():
                archive=stage/"replaced";archive.mkdir(exist_ok=True)
                os.replace(old,archive/old.name)
        os.replace(src,dst)
        write(dst.with_suffix(".json"),dict(item,key=folder.name))
