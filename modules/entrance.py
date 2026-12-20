"""Li Wenzheng Library, south portico. One self-contained, camera-independent area."""
from pathlib import Path
def build(b,options):
    from portico import kit,material,cameras,skin,stairs,lobby
    kit.reset()
    s=b.context.scene
    s.name="九龙湖 • 李文正图书馆南阶"
    folder=Path(options.get("asset_root",Path(__file__).resolve().parents[1]/"assets"/"CC0"))
    n=options.get("bays",4)
    options.setdefault("detail","4k")
    options.setdefault("sky","derelict_airfield_01_2k.hdr")
    material.setup(folder,options)
    cameras.sky(folder,options)
    skin.skin(n);skin.canopy();stairs.stairs(n);lobby.lobby();lobby.detail()
    if options.get("plants",True):
        from portico import plants
        plants.build()
    if options.get("terrace",True):
        from portico import terrace
        terrace.planted(folder,options)
        if options.get('hedge',True):terrace.understorey(folder)
    cameras.cams(options)
    if options.get('evening',True):
        from portico import rain
        rain.setup(folder,options);rain.puddles()
    if options.get("optics",True):
        from portico import optics
        optics.setup(options)
    if options.get("portfolio"):
        from portico import portfolio
        portfolio.prepare(s,options)
    s["范围"]="南立面入口、前厅和门前台阶。Z=0 为入口平台面，正 Y 朝入馆方向。"
    s["尺寸"]="按两张现场图估算，单位为米。仅作建筑可视化。"
