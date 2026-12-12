"""Original keyed coupling dog in millimetres. Copyright 2026 Stephen Shaffer. All rights reserved."""
from pathlib import Path
import argparse
import math
import cadquery as cq

def cylinder(radius, height, bottom):
    return cq.Solid.makeCylinder(radius, height, cq.Vector(0, 0, bottom), cq.Vector(0, 0, 1))

def make_dog():
    """The underside of the circular face is Z=0. The tongue projects downward."""
    face = cylinder(21, 5, 0)
    hub = cylinder(13.4, 11, 4.5)
    tongue = cq.Solid.makeBox(8, 35.6, 4, cq.Vector(-4, -17.8, -3.8))
    raw = face.fuse(hub, tongue)
    # Socket length 8.1 mm with 20.10 mm across flats; recessed head leaves 4.4 mm floor.
    socket = cq.Workplane("XY", origin=(0, 0, 7.4)).polygon(6, 20.10*2/math.sqrt(3)).extrude(9).val()
    bolt_clearance = cylinder(2.75, 15, -4.5)
    head_recess = cylinder(4.9, 7.5, -4.5)
    return raw.cut(socket, bolt_clearance, head_recess).clean()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export the original coupling dog to STEP.")
    parser.add_argument("output", type=Path, nargs="?", default=Path("removable-dog.step"))
    args = parser.parse_args()
    dog = make_dog()
    assert dog.isValid() and len(dog.Solids()) == 1
    cq.exporters.export(dog, str(args.output))
    print(f"Volume {dog.Volume():.3f} mm³")
