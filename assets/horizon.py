"""Extract only public way footprints from a local map.osm. No contributor metadata."""
from pathlib import Path
from xml.etree import ElementTree
from shapely.geometry import Point,LineString,Polygon
import argparse,json

def xy(node):
    x=(float(node.get('lon'))-118.814057)*94611
    y=(float(node.get('lat'))-31.88984)*110880
    return [round(.9978*x+.066*y-1.4,2),round(.9978*y-.066*x+48.3,2)]

def extract(file):
    here=Path(__file__).resolve().parent
    near=json.loads((here/'九龙湖场地.json').read_text('utf8'))
    doc=ElementTree.parse(file).getroot()
    positions={n.get('id'):xy(n) for n in doc.findall('node')}
    center=Point(0,48.28);ways={}
    for way in doc.findall('way'):
        ix=way.get('id')
        if ix in near['ways']:continue
        t={k.get('k'):k.get('v') for k in way.findall('tag')}
        if 'building' in t:kind,attribute='block',t['building']
        elif t.get('leisure') in ('pitch','track'):kind,attribute='field',t.get('sport',t['leisure'])
        elif t.get('natural')=='water':kind,attribute='lake',''
        elif 'highway' in t:kind,attribute='lane',t['highway']
        elif t.get('landuse') in ('forest','grass') or t.get('natural')=='wood':kind,attribute='park',''
        else:continue
        coords=[positions.get(node.get('ref')) for node in way.findall('nd')]
        if not all(coords) or len(coords)<2:continue
        if kind=='lane':shape=LineString(coords)
        else:
            if len(coords)<4 or coords[0]!=coords[-1]:continue
            shape=Polygon(coords)
            if shape.area<38:continue
        if shape.distance(center)>1590:continue
        ways[ix]=[kind,t.get('name',''),attribute,t.get('building:levels',''),coords]
    data={k:near[k] for k in ('attribution','source')}
    data['ways']=ways
    (here/'校园远景.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('osm',type=Path)
    extract(p.parse_args().osm)

