"""One-dimensional arrest energy screen. Units kg, m, s, N. Positive z travels down.
A guided moving plate couples springs; an independent-pad case removes unloaded paths.
Only first compression is considered. Never integrate forces after reaching the hard stop.
"""
import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

G = 9.80665
HERE = Path(__file__).resolve().parent

@dataclass(frozen=True)
class Spring:
    rate: float
    lost_motion: float = 0.0

def spring_state(depth, springs):
    strokes = [max(0.0, depth - s.lost_motion) for s in springs]
    return (sum(s.rate * x for s, x in zip(springs, strokes)),
            sum(0.5 * s.rate * x*x for s, x in zip(springs, strokes)))

def compression(mass, gap, approach, travel, springs, cap_g=3.0):
    """Bisection on energy gives the first nonzero turning point or residual impact energy."""
    if mass <= 0 or gap < 0 or approach < 0 or travel <= 0 or not springs:
        raise ValueError('invalid capture inputs')
    if any(s.rate <= 0 or s.lost_motion < 0 for s in springs):
        raise ValueError('spring rate and lost motion outside model')
    weight = mass * G
    incident = 0.5 * mass * approach**2 + weight*gap
    def residual(z):
        return incident + weight*z - spring_state(z, springs)[1]
    bottom_j = max(0.0, residual(travel))
    if bottom_j > 1e-9:
        depth=travel
    else:
        low,high=0.0,travel
        for _ in range(62):
            middle=(low+high)/2
            if residual(middle) > 0:
                low=middle
            else:
                high=middle
        depth=high
    force,stored=spring_state(depth,springs)
    ratio=force/weight
    return dict(compression_mm=1000.*depth,
                spring_reaction_N=force,spring_reaction_g=ratio,
                spring_energy_J=stored,remaining_hard_stop_J=bottom_j,
                hard_stop_m_s=math.sqrt(2*bottom_j/mass),
                result='bottoms' if bottom_j>1e-9 else ('force limit' if ratio>cap_g else 'within first-compression limits'))

def stiffness_window(mass, gap, approach, travel, cap_g=3.0):
    """Bounds on total engaged ideal linear spring rate for zero seating mismatch."""
    e=0.5*mass*approach**2 + mass*G*gap
    lower=2*(e+mass*G*travel)/travel**2
    upper=(cap_g*mass*G)*(cap_g*mass*G-2*mass*G)/(2*e) if e>0 else math.inf
    return lower,upper

def force_trace(mass,gap,approach,travel,springs,dt=0.00002):
    """Independent velocity-Verlet integration of first compression, from first contact."""
    v=math.sqrt(approach**2+2*G*gap);z=0.;t=0.;a=G
    rows=[]
    while v>0 and z<travel and t<1.:
        force,energy=spring_state(z,springs)
        rows.append((t,z,v,force,energy))
        zn=z+v*dt+.5*a*dt*dt
        an=G-spring_state(zn,springs)[0]/mass
        v+=.5*(a+an)*dt;z=zn;a=an;t+=dt
    # Clip crossing at the stop. A bottomed event has no computed post-impact history.
    z=min(z,travel);force,energy=spring_state(z,springs);rows.append((t,z,max(v,0.),force,energy))
    return rows

def run(mass,out):
    out.mkdir(parents=True,exist_ok=True)
    cases=[]
    for mode,k,count in [('independent G40-064',487000,2),('common G32-064',269200,3),('common R32-064',212000,4)]:
        for active in [count,count-1]:
            for tol in [.9,1.,1.1]:
                for mismatch in [0.,.0005,.001]:
                    for h,v in [(.002,.05),(.004,.05),(.002,.10)]:
                        springs=[Spring(k*tol,mismatch if i else 0.) for i in range(active)]
                        result=compression(mass,h,v,.008,springs)
                        cases.append(dict(mode=mode,active_springs=active,rate_scale=tol,seat_spread_mm=mismatch*1000,
                                          gap_mm=h*1000,approach_m_s=v,**result))
    with (out/'cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cases[0]);w.writeheader();w.writerows(cases)
    nominal=[r for r in cases if r['gap_mm']==2. and r['approach_m_s']==.05 and r['seat_spread_mm']==0.]
    limits=stiffness_window(mass,.002,.05,.008)
    rows=force_trace(mass,.002,.05,.008,[Spring(269200*.9),Spring(269200*.9,.0005)])
    with (out/'two-spring-trace.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['time_from_contact_s','downward_displacement_m','speed_m_s','reaction_N','elastic_energy_J']);w.writerows(rows)
    ref=compression(mass,.002,.05,.008,[Spring(269200*.9),Spring(269200*.9,.0005)])
    delta=abs(rows[-1][1]*1000-ref['compression_mm'])
    assert delta < .008,delta
    summary=dict(mass_kg=mass,gap_mm=2,approach_m_s=.05,available_travel_mm=8,
        admissible_total_rate_N_mm=[k*.001 for k in limits],
        independent_no_loss_and_one_side_feasible_at_all_tolerances=all(r['result'].startswith('within') for r in nominal if r['mode'].startswith('independent')),
        common_at_zero_mismatch={mode:all(r['result'].startswith('within') for r in nominal if r['mode']==mode) for mode in ('common G32-064','common R32-064')},
        cases=len(cases),numerical_crosscheck_mm=delta,
        reference_curves='G40-064 487 N/mm, G32-064 269.2 N/mm, R32-064 212 N/mm. Each ±10%. Ideal vertical guided springs, zero preload, specified seat spreads. Peak rigid impact force after bottoming is undefined. Elastic rebound is unarrested.',
        component_urls=['https://www.berger-tools.co.uk/Die_Springs/G_Yellow_Die_Spring_Iso10243_Extra_Heavy_Load/PartPage/G40-064/','https://www.berger-tools.co.uk/Die_Springs/G_Yellow_Die_Spring_Iso10243_Extra_Heavy_Load/','https://www.berger-tools.co.uk/Die_Springs/R_-_Red_Die_Spring_Iso10243_-_Heavy_Load/PartPage/R32-064/'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    return summary
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mass',required=True,type=float);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    print(json.dumps(run(a.mass,a.out),indent=2))
