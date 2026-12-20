"""Resource envelope for a single off-screen inspection of a local walkthrough."""
import contextlib, json, os, sys, threading, shutil, time
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from pipeline.resources import memory_reader, exclusive, gpu
MiB=1024**2
@contextlib.contextmanager
def measurement(out,folder,ram=2250,vram=1170,disk=260):
    cfg=json.loads((ROOT/'settings.json').read_text())
    with exclusive():
        info=gpu()
        fn,source=memory_reader()
        start=fn()
        avail=psutil.virtual_memory().available//MiB
        space=shutil.disk_usage(folder).free//MiB
        if avail < ram+cfg['reserve_ram_gib']*1024:raise RuntimeError(f'漫游测试预计占用 {ram} MiB，当前内存余量 {avail} MiB，暂缓启动')
        if space < disk+cfg['reserve_disk_gib']*1024:raise RuntimeError('预览盘余量不足')
        if info and start is not None and info['total_mib']-start<vram+cfg['reserve_vram_mib']:
            raise RuntimeError('并行图形任务占用较多，请分时验证')
        proc=psutil.Process(os.getpid())
        end=threading.Event()
        r=dict(source=source,initial_card_mib=start,card_peak_mib=start,card_delta_mib=None,
               rss_peak_mib=0,initial_ram_mib=avail,free_ram_min_mib=avail,free_disk_mib=space,
               card_total_mib=info.get('total_mib') if info else None,requested_ram_mib=ram,requested_gpu_mib=vram)
        out['resources']=r
        def probe():
            while not end.is_set():
                usage=fn()
                if usage is not None and start is not None:
                    r['card_peak_mib']=max(usage,r['card_peak_mib'])
                    r['card_delta_mib']=r['card_peak_mib']-start
                rss=0
                for q in [proc,*proc.children(recursive=True)]:
                    try:rss+=q.memory_info().rss
                    except (psutil.NoSuchProcess,psutil.AccessDenied):pass
                r['rss_peak_mib']=max(r['rss_peak_mib'],int(rss/MiB))
                r['free_ram_min_mib']=min(r['free_ram_min_mib'],psutil.virtual_memory().available//MiB)
                end.wait(.16 if source=='NVML' else 1.)
        thread=threading.Thread(target=probe,daemon=True)
        thread.start()
        try:yield
        finally:end.set();thread.join(timeout=4.)
        alerts=[]
        if r['free_ram_min_mib']<cfg['reserve_ram_gib']*1024:alerts.append('内存降至预留量以下')
        if info and r['card_peak_mib'] and info['total_mib']-r['card_peak_mib']<cfg['reserve_vram_mib']:alerts.append('空闲显存低于预留量')
        r['alerts']=alerts
        if alerts:print('复查资源',alerts,flush=True)
