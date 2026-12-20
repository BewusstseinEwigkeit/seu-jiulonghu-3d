"""Windows-first, local, one foreground-independent Blender worker per machine user."""
import contextlib, ctypes, json, os, platform, shutil, subprocess, tempfile, time
from pathlib import Path
import psutil

MiB, GiB = 2**20, 2**30
HIDE = getattr(subprocess, "CREATE_NO_WINDOW", 0)
def output(cmd):
    return subprocess.check_output(cmd, creationflags=HIDE, text=True, encoding="utf8",
                                   errors="replace", timeout=15, stderr=subprocess.DEVNULL).strip()

def blender():
    custom = os.getenv("BLENDER_BIN")
    if custom:
        p = Path(custom)
        if not p.is_file(): raise RuntimeError("BLENDER_BIN 指向的 Blender 不存在")
        return str(p)
    if shutil.which("blender"): return shutil.which("blender")
    folder = Path(os.getenv("ProgramFiles", "C:/Program Files"))/"Blender Foundation"
    bins = sorted(folder.glob("Blender */blender.exe"),key=lambda p:p.stat().st_mtime,reverse=True)
    if bins: return str(bins[0])
    raise RuntimeError("未找到 Blender。请在当前会话指定 BLENDER_BIN")

def gpu():
    try:
        line = output(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu,temperature.gpu",
                       "--format=csv,noheader,nounits"]).splitlines()[0]
        name, driver, total, free, use, temp = map(str.strip, line.split(","))
        return dict(name=name, driver=driver, total_mib=int(total), free_mib=int(free),
                    utilization_percent=int(use), temperature_c=int(temp))
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None

class CardMemory(ctypes.Structure):
    _fields_=[(n,ctypes.c_ulonglong) for n in ("total","free","used")]

def memory_reader():
    try:
        lib=ctypes.CDLL("nvml.dll" if os.name=="nt" else "libnvidia-ml.so.1")
        handle=ctypes.c_void_p()
        if lib.nvmlInit_v2() or lib.nvmlDeviceGetHandleByIndex_v2(0,ctypes.byref(handle)):
            raise OSError("NVML")
        def read():
            rec=CardMemory()
            if lib.nvmlDeviceGetMemoryInfo(handle,ctypes.byref(rec)):return None
            return rec.used//MiB
        if read()!=None:return read,"NVML"
    except (OSError,AttributeError):pass
    def fallback():
        d=gpu()
        return d["total_mib"]-d["free_mib"] if d else None
    return fallback,"nvidia-smi"

def free(path):
    path=Path(path).resolve()
    while not path.exists() and path.parent!=path:path=path.parent
    return round(shutil.disk_usage(path).free/GiB,3)

def environment(state):
    mem=psutil.virtual_memory()
    cpu=platform.processor()
    if os.name=="nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            cpu=winreg.QueryValueEx(k,"ProcessorNameString")[0]
    disks={str(p):free(p) for p in ([Path(x+":/") for x in "CDE"] if os.name=="nt" else [Path("/")]) if p.exists()}
    return dict(system=platform.platform(), cpu=cpu, cores=psutil.cpu_count(False), threads=psutil.cpu_count(),
                ram_gib=round(mem.total/GiB,2),available_gib=round(mem.available/GiB,3),gpu=gpu(),
                disks_free_gib=disks, state_free_gib=free(state), blender=output([blender(),"--version"]).splitlines()[0],
                python=platform.python_version())

@contextlib.contextmanager
def exclusive():
    # OS locks release on process exit. Never terminate an unrelated Blender session.
    path=Path(tempfile.gettempdir())/"blender-atelier-worker.lock"
    with path.open("a+b") as f:
        if not path.stat().st_size:f.write(b"1");f.flush()
        f.seek(0)
        try:
            if os.name=="nt":
                import msvcrt
                msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as e:
            raise RuntimeError("另一个工作流任务正在运行，本次没有启动第二个重进程") from e
        yield

def budget(hw,cfg,previous=None,*,size=0,frame_bytes=0,frames=0,backend="CPU",output_dir=None,metrics=None,denoiser="SCENE"):
    previous=previous or {}
    ram=hw["available_gib"]-cfg["reserve_ram_gib"]
    gpuinfo=hw.get("gpu") or {}
    vram=gpuinfo.get("free_mib",0)-cfg["reserve_vram_mib"]
    need_ram=max(1.1,previous.get("peak_rss_mib",0)*1.10/1024,.55+size*6/GiB)
    need_vram=max(1536,(previous.get("card_delta_mib") or 0)*1.3) if backend in ("OPTIX","CUDA") else 0
    # Preflight counts source data and render buffers once, not once per instance.
    if metrics:
        buffers=frame_bytes*24/MiB
        model=metrics["unique_triangles"]*110/MiB+metrics["mesh_placements"]*.001
        images=metrics["texture_mib"]*1.4
        # Full-frame denoising and CPU compositing are much more expensive than the device buffers.
        # The measured 3.8 MP portrait needed 5314 MiB. Keep that peak covered on a cold cache.
        base=.8+(model*2.2+images*1.45+metrics["objects"]*.088)/1024
        # Opt-in OptiX denoising moves the working set onto the GPU. Do not switch automatically.
        if denoiser=="OPTIX" and backend=="OPTIX":
            cpu_staging=frame_bytes*56/GiB
            need_vram=max(need_vram,960+model+images+buffers*2.20)
        else:
            cpu_staging=frame_bytes*220/GiB
            if need_vram:need_vram=max(need_vram,780+model+images+buffers)
        need_ram=max(need_ram,base+cpu_staging)
    needed=max(.2,(2*size+frame_bytes*max(1,frames)*1.28)/GiB)
    headroom=min(hw["state_free_gib"],free(output_dir) if output_dir else hw["state_free_gib"])-cfg["reserve_disk_gib"]
    errors=[]
    if need_ram>ram:errors.append(f"预计需要 {need_ram:.2f} GiB，可分配 {ram:.2f} GiB。先释放工作区内存或按分区处理")
    if need_vram and need_vram>vram:errors.append("指定 GPU 的空闲显存不足，未擅自切换设备")
    if headroom<needed:errors.append("工作区或输出盘空间不足，当前批次未启动")
    return dict(ram_budget_gib=round(ram,2), vram_budget_mib=vram if gpuinfo else None,
                disk_budget_gib=round(headroom,2),estimated_process_gib=round(need_ram,3),
                estimated_card_delta_mib=round(need_vram),estimated_disk_gib=round(needed,3),errors=errors)

def run(script,config_file,cfg,log,env,watch,device,external=None):
    threads=min(cfg["threads"],max(1,psutil.cpu_count()//2))
    cmd=[blender(),"-b","--factory-startup","--disable-autoexec","-t",str(threads),"--python-exit-code","21",
         "--python",str(script),"--",str(config_file)]
    read,source=memory_reader() if env["gpu"] else (lambda:None,"unavailable")
    before=read()
    peak=before;rss=0;counter=0;bad=0;started=time.monotonic();stop=None
    system_min=psutil.virtual_memory().available
    with open(log,"w",encoding="utf8") as out:
        p=subprocess.Popen(cmd,stderr=subprocess.STDOUT,stdout=out,creationflags=HIDE)
        task=psutil.Process(p.pid)
        try:
            while p.poll() is None:
                counter+=1
                try:rss=max(rss,task.memory_info().rss)
                except psutil.NoSuchProcess:break
                now=read()
                if now is not None:peak=now if peak is None else max(now,peak)
                avail=psutil.virtual_memory().available
                system_min=min(avail,system_min)
                if avail<cfg["emergency_ram_gib"]*GiB:reason="系统剩余内存触及应急线"
                elif now is not None and device in ("OPTIX","CUDA") and env["gpu"]["total_mib"]-now<cfg["emergency_vram_mib"]:
                    reason="显存触及应急线"
                elif min(free(d) for d in watch)<cfg["emergency_disk_gib"]:reason="剩余磁盘触及应急线"
                else:reason=None
                bad=bad+1 if reason else 0
                if bad>=3:stop=reason;break
                time.sleep(.15 if source=="NVML" else .44)
        finally:
            if p.poll() is None and (stop or __import__("sys").exc_info()[0]):p.terminate()
            p.wait()
    data=dict(worker_s=round(time.monotonic()-started,3),threads=threads,samples=counter,peak_rss_mib=round(rss/MiB,1),
              min_free_ram_gib=round(system_min/GiB,3),card_measure=source,card_start_mib=before,
              card_peak_mib=peak,card_delta_mib=peak-before if before is not None and peak is not None else None)
    if stop:raise RuntimeError(stop+"。只中止了本轮后台进程，已完成帧可复用")
    if p.returncode:
        tail=log.read_text(encoding="utf8",errors="replace").splitlines()
        lines=[s for s in tail if ("Error:" in s or "Exception:" in s) and "Error: script failed," not in s]
        raise RuntimeError((lines[-1] if lines else "Blender 意外退出，详见 "+str(log))[:430])
    return data
