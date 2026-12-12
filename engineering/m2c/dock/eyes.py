"""Original Caddie Bot receiver eyes, retaining nuts and washers. Dimensions are mm."""
import argparse
from pathlib import Path
import cadquery as cq

def box(center, size):
    corner = [c - length / 2 for c, length in zip(center, size)]
    return cq.Solid.makeBox(*size, cq.Vector(*corner))

def cylinder(radius, length, start, axis):
    return cq.Solid.makeCylinder(radius, length, cq.Vector(*start), cq.Vector(*axis))

def capture_parts():
    parts = {}
    x = -216.0
    for side, sign in (("L", 1), ("R", -1)):
        transverse = (0, sign, 0)
        for level, z in (("upper", -80.0), ("lower", -315.0)):
            position = side + level
            stem = box((x, sign * 152, z), (18, 63.5, 18))
            collar = cylinder(16, 3, (x, sign * 183.75, z), transverse)
            eye = box((x, sign * 201.75, z), (28, 30, 16))
            pin_bore = cylinder(5.35, 20, (x, sign * 202.75, z - 10), (0, 0, 1))
            retainer_shank = cylinder(8, 14.25, (x, sign * 106, z), transverse)
            lug = stem.fuse(collar, eye.cut(pin_bore), retainer_shank).clean()
            washer = cylinder(15, 2.5, (x, sign * 117.75, z), transverse)
            washer = washer.cut(cylinder(8.25, 3, (x, sign * 117.5, z), transverse))
            nut = box((x, sign * 112.5, z), (24, 10.5, 24))
            nut = nut.cut(cylinder(8, 12, (x, sign * 106.5, z), transverse))
            parts.update({f"key_eye_{position}": (lug, 7750),
                          f"eye_washer_{position}": (washer, 7850),
                          f"M16_retainer_{position}": (nut, 7850)})
    return parts

if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("output", type=Path)
    destination = arg.parse_args().output
    a = cq.Assembly(name="M2C_positive_receiver_eyes")
    for name, (shape, density) in capture_parts().items():
        a.add(shape, name=name)
    a.save(str(destination))
