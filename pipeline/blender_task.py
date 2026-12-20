"""CLI entry point inside a clean Blender process. New assets use a staging file."""
import sys,json,time,runpy,os
sys.dont_write_bytecode=True
from pathlib import Path
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inspect_scene import inspect,sha

job=json.loads(Path(sys.argv[sys.argv.index("--")+1]).read_text("utf8"))
cfg=job["settings"];report=Path(job["report"])
def put(data):
    tmp=report.with_suffix(".partial")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
    os.replace(tmp,report)

def configure(backend):
    if backend not in ("CPU","CUDA","OPTIX"):raise RuntimeError("设备选项无效")
    scene=b.context.scene
    scene.render.engine="CYCLES"
    if not b.app.build_options.cycles:raise RuntimeError("Blender 未含 Cycles")
    scene.cycles.device="CPU"
    prefs=b.context.preferences.addons["cycles"].preferences
    devices=[]
    if backend!="CPU":
        prefs.compute_device_type=backend
        prefs.get_devices()
        for d in prefs.devices:
            d.use=(d.type==backend and not devices)
            if d.use:devices.append(d.name)
        if not devices:raise RuntimeError("未找到 "+backend+" 渲染设备，拒绝静默回退")
        scene.cycles.device="GPU"
    return devices or ["CPU"]

def main():
    op=job["op"]
    info={"version":b.app.version_string,"version_hash":b.app.build_hash.decode("ascii"),
          "cycles":b.app.build_options.cycles,"worker_python":sys.version.split()[0]}
    if op=="env":
        prefs=b.context.preferences.addons["cycles"].preferences
        info.update(factory_backend=prefs.compute_device_type,devices={})
        for backend in ["CUDA","OPTIX"]:
            try:info["devices"][backend]=configure(backend)
            except (RuntimeError,TypeError):info["devices"][backend]=[]
        put(info);return
    src=job["scene"];kind=job["kind"]
    if op=="build":
        b.ops.wm.read_factory_settings(use_empty=True)
        t=time.perf_counter()
        module=Path(job["module"]).resolve()
        sys.path.insert(0,str(module.parent))
        main=runpy.run_path(str(module));main["build"](b,job.get("options",{}))
        if Path(src).exists():raise RuntimeError("临时目标已存在，不覆盖")
        b.context.preferences.filepaths.save_version=0
        b.context.view_layer.update()
        if "FINISHED" not in b.ops.wm.save_as_mainfile(filepath=src,compress=True,relative_remap=True):
            raise RuntimeError("测试或模块工程保存失败")
        info["build_s"]=round(time.perf_counter()-t,3)
        b.ops.wm.read_factory_settings(use_empty=True)
    t=time.perf_counter()
    result=b.ops.wm.open_mainfile(filepath=src,load_ui=False,use_scripts=False)
    if "FINISHED" not in result:raise RuntimeError("工程无法打开")
    if job.get("scene_name"):
        s=b.data.scenes.get(job["scene_name"])
        if not s:raise RuntimeError("指定场景不存在 "+job["scene_name"])
        b.context.window.scene=s
    b.context.view_layer.update()
    info["load_s"]=round(time.perf_counter()-t,4)
    info["blend_hash"]=sha(src);info.update(inspect(cfg,kind))
    info["scenes"]=[dict(name=s.name,frame=s.frame_current,camera=s.camera.name if s.camera else None,
                        markers=[(m.frame,m.camera.name) for m in s.timeline_markers if m.camera],
                        dimensions=[s.render.resolution_x,s.render.resolution_y]) for s in b.data.scenes]
    for meta,s in zip(info["scenes"],b.data.scenes):
        nodes=getattr(s,"compositing_node_group",None)
        meta["layer_sources"]=sorted({n.scene.name for n in nodes.nodes
            if n.type=="R_LAYERS" and n.scene and not n.mute}) if nodes and s.render.use_compositing else []
        if any(name!=s.name for name in meta["layer_sources"]):
            info["warnings"].append("合成器会使用其他场景，请核实计算成本和机位 "+s.name)
    info["active_scene"]=b.context.scene.name
    if op=="build" and job.get("options",{}).get("portfolio"):
        cameras=[s["camera"] for s in info["scenes"]]
        if len(cameras)!=2 or "映门" not in cameras:info["errors"].append("竖幅场景或摄影机重开后缺失")
        for meta in info["scenes"]:
            if meta["layer_sources"] and meta["layer_sources"]!=[meta["name"]]:
                info["errors"].append("图书馆机位引用了另一场景的合成层 "+meta["name"])
    info["renders"]=[]
    put(info)
    if info["errors"] or op!="render":return
    if info["blend_hash"]!=job["expected_hash"] or info["dependencies"]!=job["expected_dependencies"]:
        info["errors"].append("预检后场景或依赖变化，请重新预检");put(info);return
    if job["production"] and (info["uncached"] or info["unverified"]):
        info["errors"].append("正式分帧前须验证模拟缓存，避免跨帧结果不一致");put(info);return
    S=b.context.scene;options=job["options"]
    devices=configure(options["device"])
    r=S.render;r.threads_mode="FIXED";r.threads=job["threads"]
    r.resolution_x=options["width"];r.resolution_y=options["height"];r.resolution_percentage=100
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8"
    r.use_border=False;r.use_crop_to_border=False;r.use_file_extension=True;r.use_placeholder=False
    r.use_overwrite=False;r.use_persistent_data=len(job["todo"])>1
    S.cycles.samples=options["samples"];S.cycles.use_adaptive_sampling=False
    S.cycles.seed=1902;S.cycles.use_animated_seed=False
    if options.get("denoiser")=="OPTIX":
        if options["device"]!="OPTIX":raise RuntimeError("OptiX 降噪须配合 OptiX 渲染设备")
        S.cycles.use_denoising=True
        S.cycles.denoiser="OPTIX"
        if S.cycles.denoiser!="OPTIX":raise RuntimeError("无法使用指定的降噪器")
    # Do not write side outputs from a production compositor into original directories.
    queue=[getattr(S,"compositing_node_group",None)]
    visited=set()
    while queue:
        g=queue.pop()
        if not g or g in visited:continue
        visited.add(g)
        for node in g.nodes:
            if node.type=="OUTPUT_FILE":node.mute=True
            if node.type=="GROUP":queue.append(node.node_tree)
    if options.get("camera"):
        # Blender re-evaluates bound markers during render even after frame_set.
        for marker in S.timeline_markers:
            if marker.camera:marker.camera=None
    for frame in job["todo"]:
        S.frame_set(frame)
        if options.get("camera"):
            cam=S.objects.get(options["camera"])
            if not cam or cam.type!="CAMERA":raise RuntimeError("指定机位不存在")
            S.camera=cam
        dst=Path(job["stage"])/("%06d.png"%frame)
        if dst.exists():raise RuntimeError("暂存帧路径已占用")
        r.filepath=str(dst)
        t=time.perf_counter()
        if "FINISHED" not in b.ops.render.render(write_still=True) or not dst.is_file():
            raise RuntimeError("Blender 没有输出第 %s 帧"%frame)
        if options.get("camera") and S.camera.name!=options["camera"]:
            raise RuntimeError("时间轴替换了指定机位，当前结果未收录")
        stat=dict(frame=frame,camera=S.camera.name,scene=S.name,seconds=round(time.perf_counter()-t,4),device=options["device"],
                  devices=devices,denoiser=S.cycles.denoiser if S.cycles.use_denoising else None,
                  size=dst.stat().st_size,sha256=sha(dst))
        info["renders"].append(stat);put(info)
        print("FRAME_VALIDATION_PENDING",frame,stat["seconds"],flush=True)
    info["render_s"]=round(sum(v["seconds"] for v in info["renders"]),4)
    put(info)
main()
