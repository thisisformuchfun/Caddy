"""Parametric B-rep in mm in QingLoong Link_waist_yaw, +X forward, +Y left, +Z up."""
from pathlib import Path
import json,math,hashlib
import cadquery as cq
import numpy as np
P=Path(__file__).resolve().parent
X,Y=-216.,152.;BAGX=-387.5;BAGZ=-289.;RISE=50.;ZCYL=BAGZ+30.
D,T=63.5,4.7625;FACE=X-D/2;PIN=FACE-44.25
V=cq.Vector
def box(x,y,z,dx,dy,dz):return cq.Solid.makeBox(dx,dy,dz,V(x,y,z))
def cyl(r,h,point,axis=(0,0,1)):return cq.Solid.makeCylinder(r,h,V(*point),V(*axis))
def drill(body,r,p,axis,h):return body.cut(cyl(r,h,p,axis))
parts=[];static=cq.Assembly(name="mixed_receiver_waist_yaw");rem=cq.Assembly(name="bag_sleeve_waist_yaw")
def add(group,key,shape,den,kg=None,color=(.73,.76,.72)):
    raised=(group=='sleeve' or key.startswith(('bag_J','17_4_keeper','keeper_axle','keeper_switch','lower_socket')))
    if raised:shape=shape.translate((0,0,RISE))
    if group=='sleeve' and key.startswith(('carry_ear','lower_blade','heel_angle')):
        shape=shape.cut(cyl(146.2,1101,(BAGX,0,ZCYL-550)))
    bb=shape.BoundingBox()
    m=shape.Volume()*den*1e-9 if kg is None else kg
    c=shape.Center();i=np.asarray(cq.Shape.matrixOfInertia(shape))*(m/shape.Volume())*1e-6
    parts.append(dict(group=group,name=key,bounds_mm=[bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax],kg=m,cg_mm=[c.x,c.y,c.z],J_local_kgm2=i.tolist(),volume_mm3=shape.Volume(),density_kg_m3=den))
    (static if group=='fixed' else rem).add(shape,name=key,color=cq.Color(*color))
def bolt(group,k,p,a,L,diam=8):
    v=np.asarray(a);q=np.array(p)
    b=cyl(diam/2,L,q,a).fuse(cyl(.8*diam,diam*.68,q-diam*.68*v,a))
    add(group,k,b,7850)
def full():
    global static,rem
    for sg in (-1,1):
        S="L" if sg>0 else "R";y=sg*Y;py=sg*145
        outer=box(X-D/2,y-D/2,-343,D,D,343)
        inner=box(X-D/2+T,y-D/2+T,-344,D-2*T,D-2*T,345)
        rail=outer.cut(inner)
        # Spigot inserts inside the open extrusion; both pins in double shear.
        outerplug=box(X-25.8,y-25.8,-62,51.6,51.6,62)
        pad=box(-182,py-20,1,8,40,90)
        rib=box(X-18,py-18,-1,-182-(X-18),36,48)
        plug=outerplug.fuse(rib).fuse(pad)
        for zz in (14,78):
            for dy in (-12,12):
                hole=py+dy
                plug=drill(plug,4.25,(-250,hole,zz),(1,0,0),80)
                plug=drill(plug,7.4,(-250,hole,zz),(1,0,0),68)
                bolt("fixed",f"pad_bolt_{S}_{zz}_{dy}",(-182,hole,zz),(1,0,0),25)
        for zz in (-12,-33):
            for off in (-13,13):
                axis=(0,1,0);p=(X+off,y-D/2-1,zz)
                rail=drill(rail,4.25,p,axis,D+2);plug=drill(plug,4.25,p,axis,D+2)
                bolt("fixed",f"plug_bolt_{S}_{zz}_{off}",(p[0],y-D/2,zz),axis,D+3)
        # Full encircling bearing collar plus a fore-facing positive landing shelf.
        # Keyed thru-webs carry shear into the tube; the clamp friction is not credited.
        collar=box(X-D/2-3,y-D/2-3,-267,D+6,D+6,18).cut(box(X-D/2-.25,y-D/2-.25,-268,D+.5,D+.5,20))
        shoe=box(X+D/2+2.5,y-24,-267,26,48,18).fuse(collar)
        for zz,tag in ((-258,"shoe"),(-95+RISE,"bag"),(-286+RISE,"key")):
            axis=(1,0,0)
            for j,dy in enumerate((-17,17)):
                bore=(FACE-6,y+dy,zz);rail=drill(rail,3.25,bore,axis,D+12)
                if tag=="bag":plug=drill(plug,3.25,bore,axis,D+11)
                if tag=="shoe":shoe=drill(shoe,3.25,bore,axis,D+11)
                bolt("fixed",f"joint_{S}_{tag}_{j}",(FACE-4,y+dy,zz),axis,D+7,diam=6)
        add("fixed","RHS_6061_"+S,rail,2700)
        add("fixed","pad_and_spigot_"+S,plug,2700)
        add("fixed","body_arrest_collar_"+S,shoe,2700,color=(.86,.54,.15))
        # Independent rear bag seat. Actual U-shaped aperture and keeper sweep.
        backing=box(FACE-4,y-23,-104,4,46,52)
        jib=box(PIN-15,y-3,-103,FACE-4-(PIN-15),6,47)
        jib=drill(jib,2.55,(PIN+13,y-4,-64),(0,1,0),8)
        jib=drill(jib,5.75,(PIN,y-4,-75),(0,1,0),8)
        jib=jib.cut(box(PIN-5.75,y-4,-75,11.5,8,25))
        hook=backing.fuse(jib)
        for dy in (-17,17):hook=drill(hook,3.25,(FACE-5,y+dy,-95),(1,0,0),6)
        add("fixed","bag_J_seat_"+S,hook,2700)
        # The keeper lies outboard of the seat cheek. Top of pin z=-70, 2 mm slack to keeper.
        ky=y+sg*7
        keep=box(PIN-9,ky-2,-68,25,4,8)
        pinpivot=(PIN+13,ky-3,-64)
        keep=drill(keep,2.55,pinpivot,(0,1,0),7)
        add("fixed","17_4_keeper_"+S,keep,7800,color=(.9,.52,.15))
        add("fixed","keeper_axle_"+S,cyl(2.5,14,(PIN+13,y-2 if sg>0 else y-12,-64),(0,1,0)),7800)
        # Lower open-top sockets receive the two vertical locating blades.
        ledge=box(PIN-9,y-11,-324,FACE-(PIN-9),22,19).fuse(box(FACE-4,y-23,-325,4,46,47))
        ledge=ledge.cut(box(PIN-5,y-4,-320,10,8,25))
        for dy in (-17,17):ledge=drill(ledge,3.25,(FACE-5,y+dy,-286),(1,0,0),8)
        add("fixed","lower_socket_"+S,ledge,2700)
        # Non-geometric purchased return spring, position flags, separate occupancy flag, sealed wiring and hardware.
        add("fixed","keeper_switch_return_loom_"+S,box(FACE-3,y+sg*16-5,-59,11,10,15),1100,.065)
        add("fixed","backing_nuts_washers_"+S,box(X+4,y+4,-188,16,10,10),7850,.100)
        # Collar upright tangent to r=151 mm at 55 degrees from +X.
        theta=math.radians(55)*sg;rr=np.array([math.cos(theta),math.sin(theta)])
        upright=box(-2,-10,-855,4,20,799).rotate((0,0,0),(0,0,1),55*sg).translate((BAGX+151*rr[0],151*rr[1],0))
        add("sleeve","strap_spine_"+S,upright,2700)
        # Pin-base diagonal ear joins the tangent spine to the inner pin shoulder.
        # Rectangular end is out of the bag; triangular gusset under cantilever.
        pinbase=box(PIN-15,sg*133-6,-91,27,12,30)
        link=box(BAGX+83,sg*125-7,-88,PIN-5-(BAGX+83),14,21)
        base=pinbase.fuse(link)
        add("sleeve","carry_ear_"+S,base,2700)
        pos=(PIN,sg*139,-75)
        carry=cyl(5,25,pos,(0,sg,0)).fuse(cyl(7,3,(PIN,sg*164,-75),(0,sg,0)))
        add("sleeve","carry_pin_"+S,carry,7850)
        key=box(PIN-4,sg*152-3,-319.5,8,6,29)
        kbridge=box(BAGX+83,sg*137-15,-299,PIN+4-(BAGX+83),30,8)
        add("sleeve","lower_blade_"+S,key.fuse(kbridge),2700)
        # Trunnion sits on diametrically opposed sides of the lower station collar.
        trun=cyl(6,21,(BAGX,sg*148,-479),(0,sg,0)).fuse(cyl(9,3,(BAGX,sg*169,-479),(0,sg,0)))
        add("sleeve","station_trunnion_"+S,trun,7850)
        add("sleeve","structural_strap_"+S,box(BAGX-3,sg*150-1,-505,6,2,140),1000,.034)
    for z,h,t,tag in [(-95,22,1.2,"upper"),(-733,22,1.2,"lower"),(-501.5,45,2,"station")]:
        hoop=cyl(147+t,h,(BAGX,0,z)).cut(cyl(147,h+2,(BAGX,0,z-1)))
        for sign in (-1,1):
            alpha=math.radians(55*sign)
            tab=box(146.8,-8,z,5.3,16,h).rotate((0,0,0),(0,0,1),55*sign).translate((BAGX,0,0))
            # A conformal flange meets the spine; trim the nominal spine volume out of this hoop.
            spine=box(149,-10,-855,4,20,799).rotate((0,0,0),(0,0,1),55*sign).translate((BAGX,0,0))
            hoop=hoop.fuse(tab).cut(spine)
        add("sleeve","hoop_"+tag,hoop,2700)
    # Support the bottom from z=-859 downwards; reserve a 1 mm soft pad.
    for i,rot in enumerate((55,-55)):
        heel=box(-148,-13,-864-i*3,296,26,3).rotate((0,0,0),(0,0,1),rot).translate((BAGX,0,0))
        add("sleeve","heel_bar_"+str(i),heel,2700)
    add("sleeve","heel_pad",cyl(145,2,(BAGX,0,-861)),1100,.057)
    for sg in (-1,1):
        a=math.radians(sg*55)
        foot=box(-13,-8,-868,26,16,7).fuse(box(6,-8,-862,7,16,12)).rotate((0,0,0),(0,0,1),sg*55).translate((BAGX+143*math.cos(a),143*math.sin(a),0))
        add("sleeve","heel_angle_"+str(sg),foot,2700)
    add("sleeve","sleeve_fastener_allowance",box(BAGX+80,128,-384,8,12,15),7850,.118)
def summarize(g):
    rows=[p for p in parts if p['group']==g];M=sum(p['kg'] for p in rows);cg=sum(np.array(p['cg_mm'])*p['kg'] for p in rows)/M
    J=np.zeros((3,3))
    for p in rows:
        r=(np.array(p['cg_mm'])-cg)*.001;J+=np.array(p['J_local_kgm2'])+p['kg']*(np.eye(3)*(r@r)-np.outer(r,r))
    return dict(bare_kg=M,reserved_kg=1.10*M,cg_waist_m=(cg*.001).tolist(),inertia_bare_about_cg_kgm2=J.tolist(),inertia_reserved_kgm2=(J*1.10).tolist())
def main():
    full()
    for g,a in [('receiver-fixed',static),('sleeve',rem)]:a.save(str(P/(g+'.step')))
    total=cq.Assembly(name="M2b_receiver_sleeve_waist");total.add(static,name="receiver_fixed");total.add(rem,name="removable_sleeve");total.save(str(P/'receiver-and-sleeve.step'))
    cq.exporters.export(cyl(145,1100,(BAGX,0,ZCYL-550)),str(P/'full-bag-envelope.step'))
    out=dict(frame="Link_waist_yaw at neutral, mm STEP XYZ forward/left/up",to_base_link_mm=[3.5,0,-98],to_base_link_rotation=np.eye(3).tolist(),bag=dict(cg_waist_m=[BAGX/1000,0,BAGZ/1000],envelope_center_waist_m=[BAGX/1000,0,ZCYL/1000],envelope_full_m=[.290,.290,1.100]),
        fixed=summarize("fixed"),sleeve=summarize("sleeve"),parts=parts,pad_mm=dict(rear_face=-174,y=[-145,145],z=46,holes_per_group_yz=[[-12,-32],[-12,32],[12,-32],[12,32]],diameter=8.5))
    (P/'receiver.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['fixed'],out['sleeve'],flush=True)
if __name__=="__main__":main()

