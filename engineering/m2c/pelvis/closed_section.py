# Copyright (c) 2026 Stephen Shaffer. All rights reserved. See the repository LICENSE.
"""Rectangular pelvic receiver-arm section screen; dimensions mm, forces N and moments N m.

Run with Python 3.9+. No geometry files or external packages are needed.
"""
from dataclasses import dataclass
from math import hypot, sqrt
import json

@dataclass(frozen=True)
class Wrench:
    force: tuple
    moment: tuple

    def move_reference(self, old_minus_new_mm):
        x, y, z = (a / 1000 for a in old_minus_new_mm)
        fx, fy, fz = self.force
        mx, my, mz = self.moment
        return Wrench(self.force, (mx + y*fz-z*fy, my + z*fx-x*fz, mz + x*fy-y*fx))

def screen(width, height, wall, wrench, factor=1.5):
    if not (width > 2*wall > 0 and height > 2*wall and factor > 0):
        raise ValueError('Tube width and height must exceed twice the positive wall thickness.')
    bi, hi = width-2*wall, height-2*wall
    area = width*height-bi*hi
    iy = (width*height**3-bi*hi**3)/12
    iz = (height*width**3-hi*bi**3)/12
    fx, fy, fz = wrench.force
    mx, my, mz = (moment*1000 for moment in wrench.moment)
    normal = abs(fx)/area + abs(my)*height/(2*iy) + abs(mz)*width/(2*iz)
    bredt = abs(mx)/(2*(width-wall)*(height-wall)*wall)
    shear = 1.5*hypot(fy/(2*wall*bi), fz/(2*wall*hi))
    equivalent = sqrt(normal**2+3*(bredt+shear)**2)
    return dict(area_mm2=area, normal_MPa=normal, torsional_shear_MPa=bredt,
                transverse_shear_proxy_MPa=shear, factored_equivalent_MPa=factor*equivalent)

def main():
    # Signed original exercise reactions on the RIGHT pad in robot forward/left/up axes.
    # 3g arrest is hypothetical. These inputs make no assertion that a stand can impose the resultant.
    inputs = {
        'right_pad_only': Wrench((-138.845123,-30.899959,4298.318484),
                                 (610.427430,-498.209539,16.203270)),
        'right_pad_70_percent': Wrench((-97.191586,-21.629971,3008.822939),
                                       (165.531605,-348.746677,2.886621)),
    }
    # Pad at x=-174, cut x=-145. Both share y and z.
    results = {key:screen(52,90,4,load.move_reference((-29,0,0))) for key,load in inputs.items()}
    assert abs(results['right_pad_only']['factored_equivalent_MPa']-77.31)<.02
    assert abs(results['right_pad_70_percent']['factored_equivalent_MPa']-34.77)<.02
    assert screen(52,90,4,Wrench((0,0,0),(0,0,0)))['factored_equivalent_MPa']==0
    print(json.dumps(results,indent=2))
if __name__=='__main__':
    main()
