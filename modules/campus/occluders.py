"""Conservative opaque occluders taken from actual solids, independent of cameras."""
from .model import *

def slab(shape,z):
    # Every retained rectangle is a strict subset of a continuous concrete floor or roof.
    # The surface test keeps stairs, the atrium, the voids over the courtyards and open edges intact.
    candidates=[(-55.87,3.51,55.87,12.98),(-55.87,10.869,55.87,12.98),
                (-55.87,84.71,55.87,93.08),(-55.87,72.84,55.87,93.08),
                (-55.87,72.84,55.87,84.48),(-6.743,12.21,6.743,73.313),
                (-55.79,21.58,55.79,23.75),(-12.523,21.63,12.523,72.81)]
    for x0,y0,x1,y1 in [(13.62,3.54,55.943,23.72),(11.73,10.917,61.85,23.72),
                         (11.73,3.54,55.89,23.72),(11.73,13.85,61.81,23.76),
                         (6.489,21.65,12.47,72.9),(44.81,9.13,61.8,87.51),
                         (44.81,32.19,95.92,64.362),(3.73,72.812,55.891,92.989),
                         (12.6,72.81,61.81,87.209),(15.,13.921,55.89,23.73),
                         (6.572,14.,12.461,92.989)]:
        candidates.extend([(x0,y0,x1,y1),(-x1,y0,-x0,y1)])
    found=[]
    for x0,y0,x1,y1 in candidates:
        r=rect(x0,y0,x1,y1)
        if shape.covers(r) and not any(s.covers(r) for s in found):
            found.append(r)
    for r in found:
        if any(s is not r and s.covers(r) for s in found):continue
        x0,y0,x1,y1=r.bounds
        world.setdefault('barriers',[]).append([2,q(z),x0,x1,y0,y1])

def walls():
    # Only solid, axis-aligned box faces. Glazing and cutouts never participate.
    for zone,g in world['groups'].items():
        if not zone.startswith(('0','2')):continue
        for p in g['parts']:
            m,x,y,z,w,d,h=p[:7]
            if h<2.3 or max(w,d)<3.15 or min(w,d)<.07:continue
            if world['palette'][m][4] in (2,11,12,14,18) or m in ('guide','tube','light'):continue
            a,rx,ry,n,r=p[7:] or (0,0,0,0,0)
            if rx or ry or n or abs(sin(2*a))>.00003:continue
            if abs(sin(a))>.91:w,d=d,w
            eps=max(r+.021,.045)
            if d>w:plane=(0,x,y-d*.5+eps,y+d*.5-eps,z-h*.5+eps,z+h*.5-eps)
            else:plane=(1,y,x-w*.5+eps,x+w*.5-eps,z-h*.5+eps,z+h*.5-eps)
            world.setdefault('barriers',[]).append(list(map(q,plane)))

