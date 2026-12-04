"""Caddie-authored M2C closed retention hoops, side load angles and fixings. Millimetres in torso base_link. Standalone generator: python retention.py OUT.step. Requires only cadquery."""
import cadquery as cq
from pathlib import Path
HOOPS={'A_forward':190,'A_aft':310,'B_forward':211,'B_aft':344}
def box(x,y,z,dx,dy,dz): return cq.Solid.makeBox(dx,dy,dz,cq.Vector(x,y,z))
def cyl(x,y,z,rad,height,axis=(0,0,1)): return cq.Solid.makeCylinder(rad,height,cq.Vector(x,y,z),cq.Vector(*axis))
def rhs(x,y,z,width,height,length,wall):
    outer=box(x,y,z,width,length,height)
    bore=box(x+wall,y-.1,z+wall,width-2*wall,length+.2,height-2*wall)
    return outer.cut(bore)
def ann(x,y,z,od,id_,h):return cyl(x,y,z,od/2,h).cut(cyl(x,y,z-.1,id_/2,h+.2))

def geometry():
    solids={}
    def add(name,shape,density,basis):
        assert name not in solids and shape.isValid(),name
        solids[name]=(shape,density,basis)
    steel='fabricated steel; geometric 7850 kg/m3, require material certificate and weld coupons'
    for label,x in HOOPS.items():
        prefix='hoop_'+label+'_';w=16.
        top=rhs(x-w/2,-180.5,155.5,w,25,361,1.5)
        bottom=rhs(x-w/2,-180.5,-142.5,w,22,361,2)
        ties=[]
        for sgn in (-1,1):
            y=135*sgn
            # Bottom crossbar bears directly under both original lower rails. Cross sleeves carry clamp preload through its hollow section.
            bottom=bottom.cut(cyl(x,y,-142.6,3.4,22.2))
            bottom=bottom.fuse(ann(x,y,-140.5,10,6.8,18))
            ties.append(box(x-w/2,177.5 if sgn>0 else -180.5,-120.5,w,3,276))
            # Sliding captive nut block inserted inside rail before end close-out. Bolt is fully contained inside rail.
            nut=box(x-6.5,y-8.7,-118.5,13,17.4,12).cut(cyl(x,y,-118.6,3,12.2))
            add(prefix+'captive_M6_block_'+str(sgn),nut,7850,'M6 / 12 mm steel captive tapping block; actual internal threads represented at major diameter')
            bolt=cyl(x,y,-146.5,5,4).fuse(cyl(x,y,-142.5,3,34))
            add(prefix+'M6_flange_screw_'+str(sgn),bolt,7850,'M6 8.8 positive location bolts; threads modeled as nominal major envelope')
            # Contact strips sit on two shoulder lands. Keep central 170 mm strip and terminal risers free.
            add(prefix+'pad_'+str(sgn),box(x-w/2,sgn*126-30,153,w,60,2.5),1100,'2.5mm replaceable solid EPDM pad, 0.5mm nominal clearance to case roof')
        bridge=top.fuse(bottom,*ties)
        add(prefix+'welded_ring',bridge,7850,steel)
    # Separate wide, positive lateral corner receivers fixed below the case rim, one independent pair per hoop.
    # A bent steel angle carries load into bottom tray edge and a per-station structural outrigger from the lower rails.
    for label,x in HOOPS.items():
        for sgn in [-1,1]:
            # Side fence outer plane is y=177.5; new rib sits just fore/aft of the strap on the inboard side of its bottom extension.
            # A 30mm y cantilever supports the 3mm existing corner wall as a sandwich at its foot (remaining free height 33mm).
            y=146 if sgn==1 else -177.5
            ybolt=sgn*159
            arm=box(x-8,y,-118.5,16,31.5,20).cut(cyl(x,ybolt,-111,2.1,12.5))  # 10mm blind M5 tapped depth
            # screw-cylinder represents major OD; cut the mated thread volume consistently through this CAD proxy.
            arm=arm.cut(cyl(x,ybolt,-108.5,2.5,10))
            screw=cyl(x,ybolt,-108.5,2.5,13.5).fuse(cq.Solid.makeCone(2.5,5,2.5,cq.Vector(x,ybolt,-95)))
            add('M5_side_stop_'+label+'_'+str(sgn),screw,7850,'ISO 10642 M5 x 16 envelope, class 8.8, installed thread 10 mm')
            add('stop_'+label+'_'+str(sgn),arm,2700,'6061-T6 machined solid outrigger, welded to rail and underfloor; M5 threaded capture')
        # floor flange from the tray spans over each outrigger. No extra simultaneous credit for friction.
    # Long steel angles take positive lateral bearing into four independent outriggers per side.
    # Foot lands under the case; countersunk screws finish flush with its upper face.
    for sg in [-1,1]:
        fy=174.5 if sg>0 else -177.5
        ty=145 if sg>0 else -177.5
        side=box(175,fy,-95.5,196,3,42).fuse(box(180,ty,-95.5,190,32.5,3)).cut(cyl(363,-186,-73,3.25,372,axis=(0,1,0)))
        for x in HOOPS.values():
            side=side.cut(cyl(x,sg*159,-95.6,2.6,.68),cq.Solid.makeCone(2.5,5,2.5,cq.Vector(x,sg*159,-95)))
        add('side_load_angle_'+str(sg),side,7850,'S275 or stronger 3mm formed steel wear angle, flush M5 attachment; raised face gives positive side bearing')
    return solids

if __name__=="__main__":
    import sys
    out=Path(sys.argv[1]);a=cq.Assembly(name="M2C_retention"); parts=geometry()
    for n,(sh,density,basis) in parts.items():a.add(sh,name=n)
    a.save(str(out));print(len(parts), sum(sh.Volume()*rho*1e-9 for sh,rho,_ in parts.values()))
