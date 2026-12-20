"""Set all room signs once. This atlas is generated text and contains no photograph."""
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos
from pathlib import Path
import os
from . import model
from .model import faces,offset,world,group
def typeset(path):
    ttf=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyhbd.ttc'
    font=ImageFont.truetype(str(ttf),44)
    kai=ttf.with_name('simkai.ttf')
    calligraphy=ImageFont.truetype(str(kai if kai.exists() else ttf),137)
    def face(text):
        return calligraphy if text in ('饭 牛 草 堂','田原书画陈列馆') else font
    names={}
    for g in [*world['groups'].values(),*world['lib'].values()]:
        for text,*_,s in g['signs']:
            if s<3:names[text,s]=None
    if not names:return
    size=2048
    # Shelf-pack full resolution signs before reserving the two strips of book titles.
    metrics=[]
    for text,style in names:
        l,t,r,b=face(text).getbbox(text)
        metrics.append((b-t+6,r-l+6,(text,style),l,t))
    shelves=[];packed={};used=4
    for h,w,key,l,t in sorted(metrics,reverse=True):
        if w>size-9:raise ValueError(f'单块标牌过宽 {key[0]}')
        shelf=next((q for q in shelves if q[0]+w<size-4),None)
        if shelf is None:
            shelf=[4,used];shelves.append(shelf);used+=h+9
        packed[key]=shelf[0],shelf[1],w,h,l,t
        shelf[0]+=w+11
    title_y=used+9
    rows=((title_y+2*391+63)//64)*64
    if rows>4096:raise ValueError('导览图集超出单张 4K 容量，请按区域拆分')
    im=Image.new('RGBA',(size,rows),(255,255,255,0))
    draw=ImageDraw.Draw(im)
    for key,(x,y,w,h,l,t) in packed.items():
        text,s=key
        draw.text((x+3-l,y+3-t),text,font=face(text),fill=['#faf4e2','#f5ce8a','#264447'][s])
        a=x/size;v=1-(y+h)/rows;b=(x+w)/size;u=1-y/rows
        names[key]=[[a,v],[b,v],[b,u],[a,u]]
    y=title_y
    titles='现代建筑史 中国园林 线性代数 计算方法 工程力学 南京城记 光学原理 机械设计 中国画论 先秦文学史 唐诗三百首 物理学 大学化学 数字信号 建筑构造 水工结构 外国美术史 世界建筑 经典力学 江南水乡 史记 汉书 近代史 大学英语 设计原理 陶瓷艺术 江苏地理 科学史'.split()
    sf=ImageFont.truetype(str(ttf),29)
    tiny=ImageFont.truetype(str(ttf),11)
    for j,title in enumerate(titles):
        for t in (3,4):
            x=j*69+9
            v0=y+(t-3)*391
            w=61;h=370
            if v0+h>=rows:raise ValueError('书脊贴图容量不足')
            ink='#f2e8c9' if t==3 else '#403932'
            draw.line((x+5,v0+13,x+55,v0+13),fill=ink,width=2)
            for k,char in enumerate(title):draw.text((x+30,v0+46+34*k),char,font=sf,fill=ink,anchor='mm')
            draw.text((x+30,v0+251),'东南大学',font=tiny,fill=ink,anchor='mm')
            draw.rectangle((x,v0+285,x+60,v0+344),fill='#e7e4d9')
            draw.text((x+30,v0+299),'TU.'+str(16+j),font=tiny,fill='#242220',anchor='mm')
            draw.text((x+30,v0+331),str(8313+j),font=tiny,fill='#242220',anchor='mm')
            for k in range(5,56,3):draw.line((x+k,v0+308,x+k,v0+321),fill='#252525',width=1+k%2)
            names[str(j),t]=[[x/size,1-(v0+h)/rows],[(x+w)/size,1-(v0+h)/rows],[(x+w)/size,1-v0/rows],[x/size,1-v0/rows]]
    im.save(path)
    for name,g in [*world['groups'].items(),*world['lib'].items()]:
        if not g['signs']:continue
        model.batch=g
        for text,x,y,z,w,h,a,tilt,s in g['signs']:
            v=[(*offset(x,y,a,dx,-dz*sin(tilt)),z+dz*cos(tilt)) for dx,dz in [(-w*.5,-h*.5),(w*.5,-h*.5),(w*.5,h*.5),(-w*.5,h*.5)]]
            faces("wayfinding",v,[[0,1,2,3]],names[text,s])

