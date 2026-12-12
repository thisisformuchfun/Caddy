"""Autonomous station supervisor coupled to planar quasi-static unilateral bag contacts.

Distances m, forces N, time s. World vertical and cross-station roll; station is leveled
on slope. Explicit stationary robot and mobile-base kinematic servo assumptions.
"""
from math import radians,tan,sin,cos,pi
from itertools import combinations
from pathlib import Path
import csv,json
P=Path(__file__).resolve().parent
G=9.80665
def table(name,rows):
    with (P/name).open("w") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
SLEEVE_KG=json.loads((P/'parameters.json').read_text())['sleeve_reserved_kg']

DT=.025
PHASES=("register_loaded","engage_body","lift_to_contact","station_lock","transfer_to_station",
        "open_robot","clear_robot","free_body","depart_empty","park","raise_for_pickup",
        "register_empty","secure_body","lower_to_seat","relatch_robot","proof_carry",
        "open_station","lower_clear","free_loaded","depart_loaded","complete")
def step_toward(x,target,speed):
    d=target-x
    return x+max(-speed*DT,min(speed*DT,d))
class Dock:
    def __init__(self,net,slope,fault="none"):
        self.net=net;self.slope=slope;self.fault=fault
        self.mass=net+SLEEVE_KG;self.W=self.mass*G
        self.x=.45;self.y=.006;self.yaw=radians(1.2)
        self.zf=-.028;self.park_z=-.05;self.z=0;self.roll=0
        self.stage=0;self.t=0;self.start=0;self.readytime=0
        self.guide=[0.,0.];self.R=[1.,1.];self.D=[0.,0.];self.B=[0.,0.];self.pawl=True;self.park=False
        self.retries=0;self.reseat="";self.power_gap_max=0.
        if fault=="recover_offset":self.y=.018;self.yaw=radians(2.0)
        self.bag_follows_robot=True;self.trace=[];self.events=[];self.last_active=(0,1)
        self.violation=None;self.result=None;self.lost_power=False;self.began=None
        self.peak_balance=0.;self.peak_moment=0.;self.min_paths=2;self.max_fr=0.;self.min_gap=1e4
        self.z_nom=0.;self.station_weight=50.87982135*G
    @property
    def mode(self):return PHASES[self.stage]
    def positions(self):
        bx=self.x if self.bag_follows_robot else 0.
        # The two sized contact pairs lie at different lateral stations on the same sleeve.
        y=[-.152,.152,-.165,.165];roll=tan(radians(.25 if self.slope else 0))
        h=[0.,0.,self.zf-.165*roll,self.zf+.165*roll]
        if self.fault=="partial_robot_seat" and self.stage>=13:h[0]+=.008
        gap_robot=abs(bx-self.x);gap_station=abs(bx)
        valid=[gap_robot<.008,gap_robot<.008,gap_station<.008,gap_station<.008]
        if self.fault=="left_fork_missing":valid[2]=False
        return y,h,valid
    def contact(self):
        y,h,valid=self.positions();ks=(60000.,60000.,40000.,40000.,60000.,60000.);W=self.W
        # Pin-center to J-floor clearance 0.75 mm. The locating blade bottoms 0.50 mm
        # above its stop and shares load with each J floor after compliant seating.
        y=y+y[:2];h=[h[0]-.00075,h[1]-.00075,h[2],h[3],h[0]-.00050,h[1]-.00050];valid=valid+valid[:2]
        cg=.030 if self.slope else -.025
        # Equivalent roll moment includes 0.25° leveling error at bag CG.
        M=W*(cg+.264*tan(radians(.25 if self.slope else 0.)))
        poss=[i for i in range(6) if valid[i]]
        subsets=[self.last_active]
        for n in range(len(poss),1,-1):
            subsets.extend(combinations(poss,n))
        for ids in subsets:
            if len(ids)<2 or any(not valid[i] for i in ids):continue
            A=sum(ks[i] for i in ids);B=sum(ks[i]*y[i] for i in ids);C=sum(ks[i]*y[i]**2 for i in ids)
            D=A*C-B*B
            if D<=1e-10:continue
            a=sum(ks[i]*h[i] for i in ids)-W;b=sum(ks[i]*y[i]*h[i] for i in ids)-M
            z=(a*C-B*b)/D;roll=(A*b-B*a)/D
            f=[max(0.,ks[i]*(h[i]-z-y[i]*roll)) if valid[i] else 0. for i in range(6)]
            if any(i in ids and h[i]-z-y[i]*roll< -1e-9 or i not in ids and valid[i] and h[i]-z-y[i]*roll>1e-9 for i in range(6)):continue
            self.z=z;self.roll=roll;self.last_active=ids;self.seatN=f[:2];self.bladeN=f[4:];self.f=[f[0]+f[4],f[1]+f[5],f[2],f[3]]
            self.peak_balance=max(self.peak_balance,abs(sum(f)-W));self.peak_moment=max(self.peak_moment,abs(sum(u*v for u,v in zip(f,y))-M));return
        raise RuntimeError(("no static equilibrium",self.mode,self.positions()))
    def registered(self):
        return self.x<.001 and abs(self.y)<.002 and abs(self.yaw)<radians(.50)
    def approach(self):
        # Robot drives only in the basin allowed by the outer prealignment check.
        if self.fault=="bad_alignment":self.y=.035;return
        self.y=step_toward(self.y,0,.012);self.yaw=step_toward(self.yaw,0,radians(2.5))
        if abs(self.y)<.008 and abs(self.yaw)<radians(1.5):self.x=step_toward(self.x,0,.05)
    def update(self):
        s=self.mode;f=self.f;W=self.W
        robot_load=sum(f[:2]);dock_load=sum(f[2:])
        hook=[self.z+v*self.roll for v in (-.152,.152)]
        y,h,valid=self.positions();dseat=[self.z+y[k]*self.roll-h[k] for k in (2,3)]
        robot_full=robot_load>=.95*W and min(f[:2])>.13*W
        dock_full=dock_load>=.95*W and min(f[2:])>.13*W
        bothR=min(self.R)>.98;bothD=min(self.D)>.98;bothB=min(self.B)>.999
        if s.startswith("register"):self.approach()
        if s in ("depart_empty","depart_loaded"):self.x=step_toward(self.x,.45,.05)
        if s in ("engage_body","secure_body") and self.registered():
            for i in (0,1):self.B[i]=step_toward(self.B[i],float(not(self.fault=="body_yoke_missing" and i==0)),.066)
        if s in ("free_body","free_loaded"):
            for i in (0,1):self.B[i]=step_toward(self.B[i],0,.066)
        up_speed=.0071
        if s=="lift_to_contact" and min(f[2:])<.05*W and self.zf<.004:
            self.zf=step_toward(self.zf,.004,.002)
        if s=="station_lock":
            for i in (0,1):
                if min(f[2:])>.04*W and not(self.fault=="guide_missing" and i==0):self.guide[i]=step_toward(self.guide[i],1,.32)
            for i in (0,1):
                if abs(dseat[i])<.004 and valid[2+i] and not(self.fault=="miss_station_latch" and i==1):self.D[i]=step_toward(self.D[i],1,2)
        if s=="transfer_to_station" and min(self.guide)>.98 and bothD and bothB and not dock_full and self.zf<.006:self.zf+=.001*DT
        if s=="open_robot" and dock_full and bothD and bothB:
            for i in (0,1):self.R[i]=step_toward(self.R[i],0,2)
        if s in ("clear_robot","raise_for_pickup") and bothD:
            self.zf=step_toward(self.zf,.054,up_speed)
        if s=="park" and bothD:
            self.zf=step_toward(self.zf,self.park_z,up_speed)
            self.park=abs(self.zf-self.park_z)<.0001
        if s=="raise_for_pickup": self.park=False
        if s=="lower_to_seat" and bothD and bothB and self.zf>-.012 and not(min(f[:2])>.10*W and max(map(abs,hook))<.003):
            # Obstructed keyed seat physically arrests pickup instead of crushing the stop.
            if self.fault!="partial_robot_seat" or max(f[:2])<.25*W:self.zf=step_toward(self.zf,-.012,up_speed)
        if s=="relatch_robot" and self.fault=="recover_robot_latch" and self.retries==0 and self.t-self.start>1 and not bothR:
            # Restore the original load path before withdrawing the partially proved
            # keeper. Then clear the key by 8 mm and make exactly one second approach.
            if not self.reseat:self.reseat="load_fork"
            if self.reseat=="load_fork":
                if not dock_full:self.zf=step_toward(self.zf,.006,.001)
                else:self.reseat="open"
            elif self.reseat=="open":
                self.R=[step_toward(v,0,2) for v in self.R]
                if max(self.R)<.02:self.reseat="lift"
            else:
                self.zf=step_toward(self.zf,.010,up_speed)
                if min(hook)>.007:
                    self.retries=1;self.reseat="";self.stage=13;self.start=self.t;self.readytime=0.
            return
        if s=="relatch_robot" and bothD and bothB:
            for i in (0,1):
                if abs(hook[i])<.003 and valid[i] and not((self.fault=="miss_robot_latch" or self.fault=="recover_robot_latch" and self.retries==0) and i==0):self.R[i]=step_toward(self.R[i],1,2)
        if s=="proof_carry" and bothR and bothD and not robot_full:self.zf=step_toward(self.zf,-.009,.001)
        if s=="open_station" and bothR and robot_full:
            self.guide=[step_toward(g,0,.32) for g in self.guide]
            for i in (0,1):self.D[i]=step_toward(self.D[i],0,2)
        if s=="lower_clear" and bothR:self.zf=step_toward(self.zf,-.028,up_speed)
        gates=(self.registered(),bothB,min(f[2:])>.045*W,bothD and min(self.guide)>.98,dock_full and bothD,
          max(self.R)<.02 and bothD,min(hook)>.044 and bothD,max(self.B)<.001,
          self.x>.449,self.park and bothD,min(hook)>.044 and bothD,self.registered(),
          bothB,min(f[:2])>.10*W and max(map(abs,hook))<.003,bothR and bothD,
          robot_full and bothR,max(self.D)<.02 and max(self.guide)<.02 and bothR,self.zf<-.0278,
          max(self.B)<.001 and bothR,self.x>.449 and bothR,True)
        self.readytime=self.readytime+DT if gates[self.stage] else 0.
        if self.readytime>.20:
            self.events.append(dict(t=round(self.t,3),stage=s,robot_N=round(robot_load,3),fork_N=round(dock_load,3),x_m=round(self.x,4),
                fork_z_m=round(self.zf,5),r_flags=self.R.copy(),d_flags=self.D.copy(),body_flags=self.B.copy()))
            if s=="open_robot":self.bag_follows_robot=False
            if s=="open_station":self.bag_follows_robot=True
            if s=="complete":self.result="cycle complete";return
            self.stage+=1;self.start=self.t;self.readytime=0.
        elif self.t-self.start>max(20,abs(.054-self.park_z)/up_speed+3): self.result="inhibited: "+s
    def run(self,power_stage=None,trace=False):
        while self.t<240 and not self.result:
            self.contact()
            if power_stage==self.mode and self.t-self.start>=.25:
                # Spring keepers retain engagements. Evaluate one full tooth + delay
                # on a moving bag fork, then a hard ratchet stop. Body stays on
                # feet or its separate fixed saddle. No autonomous restart.
                self.began=self.t;self.lost_power=True;self.pre_z=self.zf
                self.dog_z=self.zf-.01125 if not self.park else self.park_z
                if min(self.R)<.98 and min(self.D)<.98:self.violation="lost all redundant positive retention"
                for k in range(17):
                    if not self.park:self.zf=max(self.dog_z,self.pre_z-.5*G*(k*.005)**2-.0071*(k*.005))
                    self.contact()
                    y,h,valid=self.positions()
                    for i in (0,1):
                        if self.D[i]>.98:
                            head_gap=self.z+y[i+2]*self.roll-h[i+2]
                            self.power_gap_max=max(self.power_gap_max,head_gap)
                            if head_gap>.018:self.violation="station keeper lost-motion envelope exceeded"
                        if self.R[i]>.98 and self.z+y[i]*self.roll>.0022:self.violation="robot keeper ceiling exceeded"
                self.result="inhibited: power loss / passive stop";break
            if min(self.R)<.98 and min(self.D)<.98:self.violation="no complete positive retention pair"
            if self.stage in (5,6,14,15,16) and min(self.B)<.98:self.violation="transfer while body unregistered"
            if trace and round(self.t/DT)%4==0:
                self.trace.append(dict(t=round(self.t,3),stage=self.mode,robot_approach_m=self.x,align_y_m=self.y,yaw_deg=self.yaw*180/pi,
                 fork_z_m=self.zf,bag_z_m=self.z,bag_roll_deg=self.roll*180/pi,
                 robot_L_N=self.f[0],robot_R_N=self.f[1],fork_L_N=self.f[2],fork_R_N=self.f[3],upper_seat_L_N=self.seatN[0],upper_seat_R_N=self.seatN[1],lower_blade_L_N=self.bladeN[0],lower_blade_R_N=self.bladeN[1],guide_L=self.guide[0],guide_R=self.guide[1],r_lock_L=self.R[0],r_lock_R=self.R[1],d_lock_L=self.D[0],d_lock_R=self.D[1],body_L=self.B[0],body_R=self.B[1]))
            self.update();self.t+=DT
        return dict(net_kg=self.net,slope_deg=self.slope,fault=self.fault,power_at=power_stage,
           result=self.result or "timeout",terminal=self.mode,time_s=round(self.t,3),force_residual_N=self.peak_balance,
           moment_residual_Nm=self.peak_moment,violation=self.violation,
           retry_count=self.retries,power_gap_max_mm=self.power_gap_max*1000,robot_keep=self.R,dock_keep=self.D,body_keep=self.B,bag_robot_N=sum(self.f[:2]),bag_dock_N=sum(self.f[2:]))
def main():
    out=[];events=[]
    for net in (14.,18.):
        for deg in (0.,5.):
            c=Dock(net,deg);r=c.run(trace=True);print(net,deg,r["result"],r["terminal"],flush=True);out.append(r)
            table(f"trace-{int(net)}kg-{int(deg)}deg.csv",c.trace)
            events+= [dict(net_kg=net,slope_deg=deg,**e) for e in c.events]
    for deg in (0.,5.):
        for flaw in ("guide_missing","bad_alignment","body_yoke_missing","left_fork_missing","miss_station_latch","miss_robot_latch","partial_robot_seat"):
            c=Dock(18.,deg,flaw);out.append(c.run());print(flaw,deg,out[-1]["result"],flush=True)
        for phase in PHASES[:-1]:
            # Trigger at phase entrance for very short states.
            c=Dock(18.,deg);out.append(c.run(power_stage=phase))
    for fault in ("recover_offset","recover_robot_latch"):
        out.append(Dock(18.,5.,fault).run())
    (P/"results.json").write_text(json.dumps(out,indent=2)+"\n");table("phase-events.csv",events)
    assert all(r["violation"] is None for r in out)
    assert all(r["result"]=="cycle complete" for r in out[:4])
    assert all("inhibited" in r["result"] for r in out[4:-2])
    assert all(r["result"]=="cycle complete" for r in out[-2:]) and out[-1]["retry_count"]==1
if __name__=="__main__":main()

