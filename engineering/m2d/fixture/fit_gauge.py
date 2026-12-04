"""Original, non-load-bearing RU66 installation clearance witnesses. Dimensions in mm."""
from pathlib import Path
import argparse, math
import cadquery as cq

def witness(diameter_mm, bore_mm, thickness_mm, index_holes=False):
    # Full material at the inspection edge gives an unambiguous touch indication.
    g=cq.Workplane("XY").circle(diameter_mm/2).circle(bore_mm/2).extrude(thickness_mm)
    if index_holes:
        pts=[(41.5*math.cos(math.radians(a)),41.5*math.sin(math.radians(a))) for a in range(0,360,45)]
        g=g.faces(">Z").workplane().pushPoints(pts).hole(4.6)
    return g.val()

def make(out):
    out.mkdir(parents=True,exist_ok=True)
    pieces=[("ring-actual-envelope",95,35,15,True),("ring-3mm-radial-clearance",101,35,15,True),
            ("support-3mm-radial-clearance",102,74,10,False)]
    for name,od,bore,t,indexed in pieces:
        sh=witness(od,bore,t,indexed);assert sh.isValid() and len(sh.Solids())==1
        bbox=sh.BoundingBox();assert abs(bbox.xlen-od)<.001 and abs(bbox.zlen-t)<.001
        cq.exporters.export(sh,str(out/(name+".step")))
        cq.exporters.export(sh,str(out/(name+".stl")),tolerance=.03,angularTolerance=.06)
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("output",type=Path)
    make(ap.parse_args().output)
