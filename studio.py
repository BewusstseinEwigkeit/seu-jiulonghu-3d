"""Project-local Blender workflow. Run 'python studio.py --help' from this folder."""
import argparse, datetime, json, os, shutil, sys, time, uuid
from pathlib import Path
from pipeline import frames as F, history, resources as R

ROOT=Path(__file__).resolve().parent
STATE=Path(os.getenv("STUDIO_STATE") or ROOT/".runtime").resolve()
WORKER=ROOT/"pipeline"/"blender_task.py"
CFG=F.read(ROOT/"settings.json")

class Stop(RuntimeError):pass

def safe_copy(src,dst,digest):
    if dst.exists() and F.file_id(dst)==digest:return
    dst.parent.mkdir(parents=True,exist_ok=True)
    temp=dst.with_suffix("."+uuid.uuid4().hex+".tmp")
    shutil.copy2(src,temp)
    if F.file_id(temp)!=digest:raise Stop("复制校验失败，未覆盖目标")
    os.replace(temp,dst)

def guard(plan):
    if plan["errors"]:raise Stop(" / ".join(plan["errors"]))

def snapshot(path):
    digest=F.file_id(path)
    dest=STATE/"versions"/(digest+".blend")
    safe_copy(path,dest,digest)
    return digest

def new_job():
    ref=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:9]
    folder=STATE/"jobs"/ref
    folder.mkdir(parents=True)
    return folder

def recent(slot):
    return F.read(STATE/"history"/(slot+".json"),{}).get("values",{})

def run(folder,job,hw,plan,cache=None):
    out=folder/"worker.json";request=folder/"request.json";log=folder/"blender.log"
    job.update(report=str(out),settings=CFG,threads=min(CFG["threads"],max(1,hw["threads"]//2)),stage=str(folder))
    F.write(request,job)
    device=job.get("options",{}).get("device","CPU") if job["op"]=="render" else "CPU"
    info={};errors=[];stats={}
    try:
        guard(plan)
        stats=R.run(WORKER,request,CFG,log,hw,[folder,Path(job.get("scene",folder)).parent],device)
        if not out.exists():raise Stop("后台进程没有返回可验证的检查结果")
    except (OSError,RuntimeError) as exc:errors.append(str(exc))
    finally:
        info=F.read(out,{})
        info.setdefault("errors",[]).extend(errors)
        info.update(job=folder.name,op=job["op"],runtime=stats,budget=plan)
        if cache is not None:
            try:
                F.promote(folder,cache,info.get("renders",[]),job["options"])
            except (OSError,RuntimeError) as exc:info["errors"].append(str(exc))
        warnings=info.setdefault("warnings",[])
        if stats and stats["min_free_ram_gib"]<CFG["reserve_ram_gib"]:
            warnings.append("本次实测空闲内存低于预留目标。下一次同规格任务需复核峰值")
        if stats.get("card_peak_mib") and device!="CPU" and hw.get("gpu") and hw["gpu"]["total_mib"]-stats["card_peak_mib"]<CFG["reserve_vram_mib"]:
            warnings.append("实测显存低于预留目标，须复核整卡负载")
        if stats.get("peak_rss_mib",0)>plan["estimated_process_gib"]*1024*1.1:
            warnings.append("进程实测峰值高于预估超过 10%，复核资源预算")
        F.write(folder/"report.json",info)
    return info

def catalog(args,hw):
    folder=new_job()
    data=run(folder,dict(op="env"),hw,R.budget(hw,CFG))
    data["host"]=hw
    F.write(folder/"report.json",data)
    if not data["errors"]:F.write(STATE/"environment.json",data)
    return data

def module_spec(args,hw):
    module=args.module.resolve()
    if not module.is_file() or module.suffix.lower()!=".py":raise Stop("请指定受信任的本地 Python 构建模块")
    options=F.read(args.options.resolve()) if args.options else {}
    if not isinstance(options,dict):raise Stop("参数文件须为 JSON 对象")
    if not options and args.options and not args.options.exists():raise Stop("参数文件不存在")
    inputs=[p.resolve() for p in args.input]
    if module==ROOT/"modules"/"entrance.py":
        from assets.fetch import ensure
        source=Path(options.get("asset_root") or os.getenv("STUDIO_ASSETS") or ROOT/"assets"/"CC0").resolve()
        ensure(source)
        options["asset_root"]=str(source)
        inputs.extend(sorted((module.parent/"portico").glob("*.py")))
        inputs.extend([ROOT/"assets"/"CC0.json",ROOT/"assets"/"门额轮廓.json"])
    if module==ROOT/"modules"/"assemble.py":
        for part in options.get("parts",[]):
            base=args.options.resolve().parent if args.options else ROOT
            part["file"]=str((base/part["file"]).resolve())
            zones=options.get("load_zones","all")
            if zones=="all" or part.get("zone","common") in [*zones,"common"]:
                inputs.append(Path(part["file"]))
    dep=[(str(p),F.file_id(p)) for p in sorted(set(inputs))]
    signature=F.uid([str(module),F.file_id(module),options,dep,hw["blender"],args.kind,F.file_id(WORKER)])
    return str(module),options,signature

def check(args,hw):
    path=args.scene.resolve()
    if path.suffix.lower()!=".blend":raise Stop("工程须为 .blend 文件")
    building=args.command=="build"
    if not building and not path.is_file():raise Stop("找不到工程 "+str(path))
    ident=F.uid(str(path));slot=F.uid(["scene",args.slot or ident,getattr(args,"scene_name",None)])
    size=path.stat().st_size if path.is_file() else 0
    old=F.file_id(path) if path.is_file() else None
    entry=STATE/"builds"/(ident+".json")
    cached=F.read(entry,{})
    if building:
        module,options,signature=module_spec(args,hw)
        # A same-name file edited outside the builder is never silently replaced.
        if old and old!=cached.get("hash") and not args.replace:
            raise Stop("目标含独立修改。请换新文件名，或明确需要备份后重建时使用 --replace")
        if not args.force and old and old==cached.get("hash") and signature==cached.get("signature"):
            building=False
    folder=new_job()
    job=dict(op="build" if building else "check",scene=str(path),kind=args.kind)
    if building:
        path.parent.mkdir(parents=True,exist_ok=True)
        staged=path.parent/("."+folder.name+".partial.blend")
        job.update(scene=str(staged),module=module,options=options)
    job["scene_name"]=getattr(args,"scene_name",None)
    plan=R.budget(hw,CFG,recent(slot),size=size,output_dir=path.parent)
    try:
        data=run(folder,job,hw,plan)
        if args.command=="build":data["build_reused"]=not building
        if not data["errors"] and building:
            if old!=(F.file_id(path) if path.exists() else None):raise Stop("处理期间原文件已被其他程序修改")
            if old and old!=data["blend_hash"]:data["rollback"]=snapshot(path)
            if F.file_id(staged)!=data["blend_hash"]:raise Stop("暂存工程摘要异常")
            os.replace(staged,path)
            F.write(entry,dict(hash=data["blend_hash"],signature=signature,job=folder.name))
        if not data["errors"] and not building and old!=data["blend_hash"]:raise Stop("检查期间文件发生变化，请重查")
        if data.get("metrics"):
            history.update(STATE/"history",slot,data,CFG,not data["errors"])
        F.write(folder/"report.json",data)
        return data
    finally:
        if building and staged.exists():
            # Keep an invalid candidate outside the published scene tree.
            shutil.move(str(staged),str(folder/"rejected.blend"))


def make_plan(args,hw,data):
    frames=F.parse(args.frames)
    if min(frames)<data["frames"][0] or max(frames)>data["frames"][1]:
        raise Stop("请求超出工程的帧范围")
    if min(args.width,args.height)<16 or max(args.width,args.height)>65536 or not 1<=args.samples<=16777216:
        raise Stop("分辨率或采样数超出支持范围")
    options=dict(width=args.width,height=args.height,samples=args.samples,device=args.device,camera=args.camera,scene_name=args.scene_name)
    if args.denoiser=="OPTIX":
        if args.device!="OPTIX":raise Stop("OptiX 降噪需要指定 OptiX 设备")
        options["denoiser"]="OPTIX"
    view=next((s for s in data.get("scenes",[]) if s["name"]==data.get("active_scene")),{})
    markers=sorted(view.get("markers",[]))
    angles=[args.camera] if args.camera else sorted({next((c for f,c in reversed(markers) if f<=n),view.get("camera")) for n in frames})
    slot=F.uid(["render",args.slot or str(args.scene.resolve()),angles,options])
    engine=F.uid([F.file_id(WORKER),hw["blender"],hw["gpu"]["driver"] if hw["gpu"] and args.device!="CPU" else hw["cpu"]])
    cache=STATE/"frames"/F.key(data,options,engine)
    valid=F.scan(cache,frames,options)
    redo=F.parse(args.redo) if args.redo else []
    if not set(redo)<=set(frames):raise Stop("指定补算帧须在请求范围内")
    todo=sorted(set(valid["missing"]+valid["damaged"]+redo))
    # A single still is distinct from an approved animation job.
    long=(len(frames)>CFG["max_preview_frames"] or
          (len(frames)>1 and (max(args.width,args.height)>CFG["max_preview_width"] or args.samples>CFG["max_preview_samples"])) or
          max(args.width,args.height)>CFG["max_still_edge"] or args.samples>CFG["max_still_samples"])
    token=F.uid([cache.name,frames,redo])[:16]
    prior=recent(slot)
    budget=R.budget(hw,CFG,prior,size=data["metrics"]["file_bytes"],frame_bytes=args.width*args.height*4,
                    frames=len(todo),backend=args.device,output_dir=cache,metrics=data["metrics"],denoiser=args.denoiser)
    if not todo:
        # Validation already finished. No second Blender launch or new frames are required.
        budget.update(estimated_process_gib=0,estimated_card_delta_mib=0,estimated_disk_gib=0,errors=[])
    if prior.get("mean_frame_s"):budget["estimated_render_s"]=round(len(todo)*prior["mean_frame_s"],1)
    plan=dict(cache=str(cache),key=cache.name,options=options,frames=frames,todo=todo,precheck=data["job"],
              production=long,approval_token=token if long else None,budget=budget,**valid)
    F.write(STATE/"jobs"/data["job"]/"plan.json",plan)
    return plan,slot

def render(args,data):
    hw=R.environment(STATE)
    plan,slot=make_plan(args,hw,data)
    data["plan"]=plan
    def finish():
        F.write(STATE/"jobs"/data["job"]/"report.json",data)
        return data
    if args.command=="plan":return finish()
    if args.command=="verify":
        if plan["missing"] or plan["damaged"]:data["errors"].append("发现缺帧或坏帧")
        return finish()
    if not plan["todo"]:return finish()
    if plan["production"] and args.approve!=plan["approval_token"]:
        data["errors"].append("仅完成估算。长任务需要在本人明确确认后才可以使用对应计划码")
        return finish()
    if plan["budget"]["errors"]:
        data["errors"].extend(plan["budget"]["errors"])
        return finish()
    folder=new_job()
    job=dict(op="render",scene=str(args.scene.resolve()),scene_name=args.scene_name,kind="scene",expected_hash=data["blend_hash"],
             expected_dependencies=data["dependencies"],options=plan["options"],production=plan["production"],todo=plan["todo"])
    cache=Path(plan["cache"])
    result=run(folder,job,hw,plan["budget"],cache=cache)
    result["plan"]=plan
    result["after"]=F.scan(cache,plan["frames"],plan["options"])
    if result["after"]["missing"] or result["after"]["damaged"]:result["errors"].append("部分帧未完成，可用相同参数继续")
    if result.get("metrics"):
        history.update(STATE/"history",slot,result,CFG,not result["errors"])
    F.write(folder/"report.json",result)
    return result

def cli():
    parser=argparse.ArgumentParser(description="Blender 工程预检、版本管理与增量渲染")
    parser.add_argument("--json",action="store_true",help="返回 JSON")
    actions=parser.add_subparsers(dest="command",required=True)
    actions.add_parser("env",help="检测系统与 Blender 渲染设备")
    for op,title in [("build","构建并验收模块"),("check","只读检查工程"),("plan","只估算"),("render","只补算缺失帧"),("verify","校验帧缓存")]:
        p=actions.add_parser(op,help=title)
        if op=="build":
            p.add_argument("module",type=Path)
            p.add_argument("--options",type=Path,help="JSON 模块参数")
            p.add_argument("--input",type=Path,action="append",default=[],help="参与构建的附加输入，可重复")
            p.add_argument("--replace",action="store_true",help="保留独立编辑的回退副本，再重建")
            p.add_argument("--force",action="store_true",help="忽略模块缓存")
        p.add_argument("scene",type=Path)
        p.add_argument("--scene-name",help="工程内指定场景")
        p.add_argument("--slot",help="同一工程的版本对比组名")
        if op in ("build","check"):
            p.add_argument("--kind",choices=["scene","asset"],default="scene")
        else:
            p.set_defaults(kind="scene")
            p.add_argument("--device",choices=["OPTIX","CPU","CUDA"],default="OPTIX")
            p.add_argument("--denoiser",choices=["SCENE","OPTIX"],default="SCENE",help="保留场景设置，或明确改用 OptiX 降噪")
            p.add_argument("--frames",default="1")
            p.add_argument("--width",type=int,default=800);p.add_argument("--height",type=int,default=450)
            p.add_argument("--samples",type=int,default=12)
            p.add_argument("--camera",help="已存在的相机名称")
            p.add_argument("--redo",help="指定强制重算帧")
            p.add_argument("--approve",help="主人明确批准后的长任务计划码")
    return parser.parse_args()

def execute(args):
    if CFG["max_heavy_jobs"]!=1:raise Stop("本地工作流只支持一个重任务，检查 settings.json")
    STATE.mkdir(parents=True,exist_ok=True)
    with R.exclusive():
        hw=R.environment(STATE)
        if args.command=="env":return catalog(args,hw)
        data=check(args,hw)
        if data["errors"] or args.command in ("build","check"):return data
        return render(args,data)

def show(data):
    if data.get("host"):
        hw=data["host"]
        print(hw["system"],hw["cpu"],hw["ram_gib"],"GiB",hw["blender"])
        print("可用内存 GiB",hw["available_gib"],"空闲磁盘 GiB",hw["disks_free_gib"],"加速设备",data.get("devices"),"显卡",hw["gpu"])
    if data.get("metrics"):
        m=data["metrics"];rt=data["runtime"]
        print(f'{m["objects"]} 个物体，{m["meshes"]} 份网格，{m["unique_triangles"]:,} 个源三角面，展开后约 {m["placed_triangles"]:,} 个')
        print(f'打开 {data["load_s"]} 秒，进程峰值 {rt.get("peak_rss_mib")} MiB，整卡增量 {rt.get("card_delta_mib")} MiB')
        if data.get("build_reused"):print("源和参数未变，复用工程并重新检查")
    if "plan" in data:
        p=data["plan"]
        print("帧目录",p["cache"])
        print("可复用",len(p["ok"]),"缺失",len(p["missing"]),"损坏",len(p["damaged"]),"本次已渲染",len(data.get("renders",[])))
        print("资源估算",p["budget"])
        if p["approval_token"]:print("长任务计划码",p["approval_token"])
    if data.get("renders"):print("单帧实测秒数",[(x["frame"],x["seconds"]) for x in data["renders"]])
    for msg in data.get("warnings",[])[:15]:print("复核",msg)
    for msg in data.get("errors",[])[:15]:print("拦截",msg)
    if data.get("job"):print("记录",STATE/"jobs"/data["job"]/"report.json")

if __name__=="__main__":
    args=cli()
    try:data=execute(args)
    except (RuntimeError,ValueError,OSError,KeyError) as exc:data=dict(errors=[str(exc)])
    if args.json:print(json.dumps(data,ensure_ascii=False))
    else:show(data)
    sys.exit(2 if data.get("errors") else 0)
