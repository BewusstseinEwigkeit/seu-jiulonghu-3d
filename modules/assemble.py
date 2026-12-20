"""Link reusable collections at world coordinates. No geometry or materials are copied."""
from pathlib import Path

def build(b,options):
    s=b.context.scene
    s.name=options.get("name","分区装配")
    active=options.get("load_zones","all")
    if active!="all" and not isinstance(active,list):raise ValueError("load_zones 须为 all 或分区名称列表")
    known=set();loaded=set()
    for part in options["parts"]:
        zone=part.get("zone","common")
        known.add(zone)
        if active!="all" and zone!="common" and zone not in active:continue
        path=Path(part["file"]).resolve()
        name=part["collection"]
        if (path,name) in loaded:raise ValueError("重复链接同一集合，请改用集合实例 "+name)
        with b.data.libraries.load(str(path),link=True,relative=True) as (source,target):
            if name not in source.collections:raise ValueError("源文件缺少集合 "+name)
            target.collections=[name]
        s.collection.children.link(target.collections[0])
        loaded.add((path,name))
    if active!="all" and set(active)-known:raise ValueError("指定的分区不存在")
    if not loaded:raise ValueError("没有可装配的分区")
    if options.get("camera"):
        s.camera=s.objects.get(options["camera"])
        if not s.camera:raise ValueError("装配未载入指定摄影机")
    s.frame_start,s.frame_end=options.get("range",[1,4])
    s.render.engine="CYCLES"
