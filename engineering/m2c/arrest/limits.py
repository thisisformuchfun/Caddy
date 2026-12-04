"""Bound first-compression gap over declared spring count, seating error and rate extremes."""
from pathlib import Path
import argparse,itertools,json
from capture import Spring,compression,G
CANDIDATES={'independent G40-064':(487000.,2),'common G32-064':(269200.,3),'common R32-064':(212000.,4)}
def combinations(k,installed,spread):
    # Every combination of low/high catalog rate. The earliest contact is indexed zero;
    # compare every other spring's zero/max extra seat gap and one missing unit.
    for active in [installed-1,installed]:
        for rates in itertools.combinations_with_replacement((.9*k,1.1*k),active):
            for delays in itertools.product([0.,spread],repeat=active):
                if min(delays)>0.:continue
                yield [Spring(a,b) for a,b in zip(rates,delays)]
def maxgap(mass,speed,springs):
    lo,hi=0.,.020
    for _ in range(32):
        mid=(lo+hi)/2
        if compression(mass,mid,speed,.008,springs)['result'].startswith('within'):lo=mid
        else:hi=mid
    return lo
def run(mass,path):
    result=[]
    for name,(k,n) in CANDIDATES.items():
        for speed in (.05,.10):
            for spread in (0.,.0005,.001):
                best=1.;worst=None
                for springs in combinations(k,n,spread):
                    gap=maxgap(mass,speed,springs)
                    if gap<best:
                        best=gap;worst=[dict(rate_N_mm=s.rate*.001,seating_delay_mm=1000*s.lost_motion) for s in springs]
                result.append(dict(arrangement=name,mass_kg=mass,approach_m_s=speed,max_seat_spread_mm=spread*1000,
                                   max_all_corners_free_gap_mm=1000*best,go_at_2mm=best>=.002,governing_springs=worst))
    path.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mass',type=float);a.add_argument('output',type=Path);p=a.parse_args();run(p.mass,p.output)
