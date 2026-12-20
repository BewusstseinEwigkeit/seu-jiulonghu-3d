"""Build a local comparison viewer from checked original frames. It never resizes or grades them."""
from pathlib import Path
from PIL import Image,ImageStat
import hashlib,json,os
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'李文正图书馆·全馆预览'

def read_image(path):
    with Image.open(path) as im:
        im.load()
        if im.format!='PNG' or min(im.size)<480 or max(ImageStat.Stat(im).stddev)<8:
            raise ValueError('画面缺失或尺寸不符 '+path.name)
        return im.size,hashlib.sha256(path.read_bytes()).hexdigest()

def build(folder,pairs):
    result=[]
    for item in pairs:
        for fn in [item['file'],item.get('old')]:
            if not fn:continue
            if Path(fn).name!=fn:raise ValueError('预览必须在本目录')
            p=folder/fn
            shape,digest=read_image(p)
            expect=item['sha'] if fn==item['file'] else item['old_sha']
            if digest!=expect or shape!=(item['width'],item['height']):
                raise ValueError('图片不再匹配 '+fn)
        result.append({k:v for k,v in item.items() if k in ('id','file','old','title','width','height','kind','night')})
    if not result:raise ValueError('没有有效画面')
    text=Path(__file__).with_name('plates.html').read_text('utf8')
    src=text.replace('/*PLATES*/[]',json.dumps(result,ensure_ascii=False).replace('</','<\\/'))
    target=folder/'室内对照.html'
    if not target.exists() or src!=target.read_text('utf8'):
        temp=target.with_suffix('.html.partial');temp.write_text(src,'utf8',newline='\n');os.replace(temp,target)
    return target

def from_receipt(folder,receipt):
    return build(folder,json.loads(receipt.read_text('utf8'))['plates'])

if __name__=='__main__':print(from_receipt(OUT,ROOT/'验收'/'全馆实测.json'))
