"""Smooth cable corridors. Coordinates mm base_link. Centerline curvature checked numerically."""
import numpy as np
from scipy.interpolate import splprep,splev
import cadquery as cq
def smooth(points,radius):
    t,_=splprep(np.array(points,dtype=float).T,s=0)
    u=np.linspace(0,1,501)
    p,d,dd=[np.array(splev(u,t,der=i)).T for i in range(3)]
    curvature=np.linalg.norm(np.cross(d,dd),axis=1)/np.linalg.norm(d,axis=1)**3
    curve=cq.Edge.makeSpline([cq.Vector(*x) for x in p[::10]])
    axis=cq.Wire.assembleEdges([curve]);d0=d[0]/np.linalg.norm(d[0])
    solid=cq.Workplane(cq.Plane(origin=tuple(p[0]),normal=tuple(d0))).circle(radius).sweep(axis,isFrenet=True).val()
    return solid,p[::10],1/curvature.max(),np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
HV=[[231,132,239],[218,177,218],[195,202,172],[172,206,110],[110,185,55],[-67,183,55],[-144,154,90],[-165,140,170],[-173,132,360],[-194,150,417],[-236,163,442],[-307,160,462],[-365,133,481]]
# Independent common low-voltage/data feed. One purchased harness mass retained from M2.
# Endpoints denote torso-side connectors; moving arm/leg cable trees elsewhere in donor.
COMMON={
 'loom_main':(.205,6,[[-363,-95,480],[-340,-91,456],[-270,-82,451],[-201,-75,427],[-167,-65,385],[-154,-45,323],[-153,-40,260]]),
 'loom_shoulder_left':(.080,4,[[-154,-45,323],[-153,0,322],[-154,65,325],[-148,111,329],[-136,127,337],[-120,134,342]]),
 'loom_shoulder_right':(.075,4,[[-154,-45,323],[-154,-88,325],[-148,-111,329],[-136,-127,337],[-120,-134,342]]),
 'loom_waist':(.135,5,[[-153,-40,260],[-152,-74,210],[-146,-109,162],[-142,-135,111],[-130,-143,53],[-119,-132,12],[-111,-116,-12]])}
