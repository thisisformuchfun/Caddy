"""Caddie-authored D2 modification of isolated M2C members. All dimensions mm, fixed torso base_link."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from retention import rhs,box,cyl,HOOPS
def revised(name,old):
    if name.endswith('_welded_ring') and name.startswith('hoop_'):
        key=name[len('hoop_'):-len('_welded_ring')];x=HOOPS[key]
        # Add 0.5 mm inside the upper tube cavity, preserving its outer profile.
        s=old.fuse(rhs(x-8+1.5,-180.5,157,13,22,361,.5))
        # 1.0mm relief over the thickened side angle. 2.0 mm net tie; 0.25 mm free.
        for sg in (-1,1):
            y=177.4 if sg>0 else -178.5
            s=s.cut(box(x-8.1,y,-96,16.2,1.1,43))
        return s
    if name.startswith('side_load_angle_'):
        sg=int(name.split('_')[-1]);lo=173.75 if sg>0 else -178.25
        # Custom machined L-section at the whole original 150 mm pad length. Both legs 4.5 mm.
        web=box(180,lo,-95.5,171,4.5,42);ty=145 if sg>0 else -177.5
        foot=box(180,ty,-97,190,32.5,1.5)
        for x in HOOPS.values():foot=foot.cut(cyl(x,sg*159,-97.1,2.65,1.7))
        return old.fuse(web,foot)
    if name=='tray_floor':
        for sg in (-1,1):
            ty=144.9 if sg>0 else -177.6
            old=old.cut(box(179.9,ty,-97,190.2,32.7,1.6))
        return old
    if name in ('L_side_pads','R_side_pads'):
        # Remove liner from its steel side only. Casing contact and the outward face of pack stay fixed.
        sg=1 if name.startswith('L') else -1
        return box(197,172.5 if sg>0 else -173.75,-89,150,1.25,18)
    return old
