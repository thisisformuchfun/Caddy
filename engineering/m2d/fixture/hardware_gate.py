"""Evaluate a 10-second static plateau from calibrated bench data. Project acceptance screens."""
import argparse,csv,json,sys
from pathlib import Path
import numpy as np
from transducer import STRUTS,FS_N,pad_wrench
def verify(rows,target,share,material_strain_limit,expected_pads):
    if not rows:
        raise ValueError("empty trace")
    cols={k:np.asarray([float(row[k]) for row in rows]) for k in rows[0]}
    if any(not np.isfinite(x).all() for x in cols.values()):raise ValueError("nonfinite sample")
    t=cols["time_s"];dt=np.diff(t)
    checks={"at_least_10s":len(t)>1 and t[-1]-t[0]>=10-1e-8,
            "ordered_100hz_or_faster":len(dt)>0 and np.all((dt>0)&(dt<=.0101))}
    wrench={}
    for side in ("L","R"):
        values=np.column_stack([cols[side+"_"+name+"_N"] for name,_,_ in STRUTS])
        checks[side+"_below_80pct_FS"]=np.max(abs(values))<=.8*FS_N
        w=np.array([pad_wrench(side,x) for x in values]);wrench[side]=w
        # Tolerance is per channel with a floor near a zero target. Includes measurement error.
        limit=np.maximum(.05*abs(target[side]),[50.,50.,50.,10.,10.,10.])
        checks[side+"_target_wrench"]=np.all(abs(w-target[side])<=limit)
        checks[side+"_actual_key_state"]=np.all(cols[side+"_positive_keys"]==int(side in expected_pads))
    z=wrench["L"][:,2]+wrench["R"][:,2]
    checks["positive_total_and_split"]=bool(np.all(z>0) and np.all(abs(wrench["L"][:,2]/z-share)<=.03))
    checks["no_release_or_backup_contact"]=np.all(cols["release_or_backup_contact"]==0)
    checks["motor_shunt_witness_clear"]=np.all(cols["motor_shunt_contact"]==0)
    checks["strain_within_limit"]=np.max(abs(cols["peak_abs_gauge_ue"]))<=material_strain_limit
    checks["permanent_set_below_0p2mm"]=np.max(abs(cols["residual_set_mm"]))<=.20
    return {"status":"pass" if all(checks.values()) else "fail","checks":{k:bool(v) for k,v in checks.items()},
            "samples":len(t),"window_s":float(t[-1]-t[0])}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("csv",type=Path);p.add_argument("envelope",type=Path)
    p.add_argument("pose");p.add_argument("share",type=float);p.add_argument("--strain-limit-ue",type=float,required=True)
    a=p.parse_args()
    if not (0<a.strain_limit_ue<10000):sys.exit("set the coupon-derived apparent strain limit")
    selected=[q for q in json.loads(a.envelope.read_text())["rows"] if q["pose"]==a.pose and abs(q["left_share"]-a.share)<1e-8]
    if not selected:sys.exit("no matching reference case")
    target={s:np.zeros(6) for s in ("L","R")}
    for q in selected:target[q["pad"]]=np.array(q["force_and_moment_SI"])
    with a.csv.open() as f:r=verify(list(csv.DictReader(f)),target,a.share,a.strain_limit_ue,{q["pad"] for q in selected})
    print(json.dumps(r,indent=2));sys.exit(0 if r["status"]=="pass" else 1)
