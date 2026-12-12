"""Local station re-index, closed in the registered waist datum. All dimensions mm.
Station-side equipment mass in the global ground check is the previous station allowance.
Custom fork brackets/yokes require final machine design and weighing.
"""
from pathlib import Path
import math,json
import cadquery as cq
from cad import box,cyl,BAGX,PIN,Y
P=Path(__file__).resolve().parent
def make():
    A=cq.Assembly(name="station_closed");n=[]
    def put(name,shape,group,color):
        A.add(shape,name=name,color=cq.Color(*color));n.append(dict(name=name,group=group))
    steel=(.30,.41,.40);fork=(.91,.64,.19);guide=(.64,.77,.73);lock=(.89,.39,.14)
    for sg in (-1,1):
        side='L' if sg==1 else 'R'
        def B(x,y,z,dx,dy,dz):return box(x-dx/2,sg*y-dy/2,z-dz/2,dx,dy,dz)
        # Only the carried bag has a load path into this carriage.
        put('fork_mast_'+side,B(BAGX-118,247,-495,50,50,1130),'ground',steel)
        put('fork_carriage_'+side,B(BAGX-102,237,-533,37,40,340),'lift',fork)
        put('fork_arm_'+side,B(BAGX-53,221,-445,134,26,18),'lift',fork)
        put('fork_seat_'+side,B(BAGX,191,-443,25,65,16),'lift',fork)
        # Seat top -435, trunnion center -429 with r=6.
        # The spring crosshead captures the trunnion with 18mm vertical lost motion.
        put('fork_outer_cheek_'+side,B(BAGX,177,-427,23,5,42),'lift',fork)
        put('fork_lock_'+side,B(BAGX,166,-403,22,23,4),'dock_lock_'+side,lock)
        # Index on the R148.2 lower hoop centered around z=-672. Fore/aft roller pairs
        # retract outboard together; opposed contacts close the sagittal pitch DOF.
        for s in (-1,1):
            xc=BAGX+s*70;yc=math.sqrt((148.2+8+.8)**2-70**2)
            put('roller_'+side+str(s),cyl(8,12,(xc,sg*yc,-679)), 'guide_'+side,guide)
            put('roller_pin_'+side+str(s),cyl(3,10,(xc,sg*yc,-689)), 'guide_'+side,steel)
            # Slider below hoop joins rollers without sweeping across the bag bore.
            shape=B(xc,(yc+213)/2,-685,14,213-yc,5).cut(cyl(146,10,(BAGX,0,-690)))
            put('roller_arm_'+side+str(s),shape,'guide_'+side,guide)
        put('roller_bar_'+side,B(BAGX,212,-685,154,12,10),'guide_'+side,guide)
        put('lower_mount_'+side,B(BAGX-48,234,-686,125,24,14),'lift',fork)
        # Separate passive body load path on the station mast and linked yokes.
        mast=B(-169,300,-543,50.8,50.8,1100)
        for tag,x0,zz,th,h in [('body_saddle_',-169,-278,20,18),('upper_yoke_',-173,-19,16,28)]:
            bore=B(x0,300,zz,th+1.0,90,h+1)
            mast=mast.cut(bore)
            outer=B(x0,324,zz,th+10,60,h+10).cut(B(x0,324,zz,th+1,62,h+1))
            put(tag+'linear_bushing_'+side,outer,'ground',steel)
            bar=B(x0,252,zz,th,202,h)
            # At full insertion a station-side spring pin enters the steel sliding bar.
            # Beam carries body weight through the horizontal bushing faces on the mast.
            loc=(x0,sg*340,zz-h/2-2)
            hole=cyl(6.5,h+4,loc)
            bar=bar.cut(hole)
            put(tag+side,bar,'body_'+side,guide)
        put('body_mast_'+side,mast,'ground',steel)
        put('runner_'+side,B(BAGX+75,380,-1070,1150,40,38),'ground',steel)
    return A,n
def main():
    a,n=make();a.save(str(P/'station-interface.step'))
    (P/'station-groups.json').write_text(json.dumps(n,indent=1)+'\n')
if __name__=='__main__':main()
