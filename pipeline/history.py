"""Numerical baselines per named scene and per rendering profile."""
import statistics
from .frames import read,write

def values(data):
    record=dict(data.get("metrics",{}))
    for k in ("load_s","audit_s","build_s"):
        if k in data:record[k]=data[k]
    for k in ("peak_rss_mib","card_delta_mib","card_peak_mib","min_free_ram_gib"):
        val=data.get("runtime",{}).get(k)
        if val is not None:record[k]=val
    if data.get("renders"):
        record["mean_frame_s"]=round(statistics.mean(f["seconds"] for f in data["renders"]),4)
    return record

def compare(current,previous,threshold):
    diff={};alerts=[]
    # Reuse and measurements of spare capacity are informative, not costs.
    not_cost={"min_free_ram_gib","linked_reuses","shared_meshes","collection_instances","card_peak_mib"}
    for k,v in current.items():
        if k not in previous or v==previous[k]:continue
        old=previous[k];delta=round(v-old,4)
        pct=round(100*delta/old,1) if old else None
        diff[k]={"before":old,"after":v,"delta":delta,"percent":pct}
        if delta<=0 or k in not_cost:continue
        if pct is not None and pct<threshold:continue
        if k.endswith("_s") and delta<.25:continue
        if k in ("peak_rss_mib","card_delta_mib") and delta<128:continue
        alerts.append(k)
    return diff,alerts

def update(folder,slot,data,cfg,accept):
    path=folder/(slot+".json")
    prev=read(path,{})
    current=values(data)
    data["previous_job"]=prev.get("job")
    # The last successful revision owns the model baseline. Time and memory depend on the operation.
    op=data["op"]
    perf=prev.get("operations",{})
    last=prev.get("values",{}).copy()
    runtime={k:v for k,v in current.items() if k not in data.get("metrics",{})}
    for k in runtime:last.pop(k,None)
    last.update(perf.get(op,{}))
    data["delta"],data["growth"]=compare(current,last,cfg["review_growth_percent"])
    if data["growth"]:data.setdefault("warnings",[]).append("增长需复核 "+"、".join(data["growth"]))
    if accept:
        perf[op]=runtime
        write(path,dict(job=data["job"],values=current,operations=perf,blend_hash=data.get("blend_hash")))
