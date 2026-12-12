"""Sensitivity to surveyed pickup, direction and calibration errors. Synthetic, no hardware data."""
from pathlib import Path
import argparse,json
import numpy as np
from transducer import FS_N, STRUTS, pad_to_cassette, matrix
def simulate(envelope, trials=1000, seed=18421, tolerance_scale=1.):
    rng=np.random.default_rng(seed)
    pos=np.array([p for _,p,_ in STRUTS]); u=np.array([v for _,_,v in STRUTS]); nominal=matrix()
    rows=envelope["rows"];sides=[r["pad"] for r in rows]
    target=np.array([r["force_and_moment_SI"] for r in rows])
    offsets=np.array([pad_to_cassette(s) for s in sides])
    ref=target.copy();ref[:,3:]+=np.cross(offsets,target[:,:3])
    maxerr=np.zeros((trials,6));limit=np.maximum(abs(target)*.05,[50,50,50,10,10,10]);gated=0
    for i in range(trials):
        # Uniform signed tilt around a random transverse unit axis at each pickup.
        v=rng.normal(size=(6,3));v-=np.sum(v*u,axis=1)[:,None]*u;v/=np.linalg.norm(v,axis=1)[:,None]
        angle=rng.uniform(-np.deg2rad(.2),np.deg2rad(.2),size=(6,1))*tolerance_scale
        actual=u*np.cos(angle)+v*np.sin(angle)
        true_pos=pos+rng.uniform(-.0005,.0005,size=(6,3))*tolerance_scale
        M=np.vstack([actual.T,np.cross(true_pos,actual).T])
        measured=np.linalg.solve(M,ref.T).T
        # Residual compensated bias bounded at 5 N and scale at 0.15% per channel.
        measured*=1+rng.uniform(-.0015,.0015,(1,6))*tolerance_scale;measured+=rng.uniform(-5,5,(1,6))*tolerance_scale
        inferred=measured@nominal.T;inferred[:,3:]-=np.cross(offsets,inferred[:,:3])
        err=abs(inferred-target);maxerr[i]=err.max(axis=0);gated+=int(np.all(err<=limit))
    return dict(tolerance_scale=tolerance_scale,seed=seed,virtual_calibrations=trials,reference_rows=len(rows),commissioning_models_inside_plateau_measurement_tolerance=gated,
                axes=["Fx_N","Fy_N","Fz_N","Mx_Nm","My_Nm","Mz_Nm"],largest_sampled_abs_error=maxerr.max(axis=0).tolist(),
                q95_over_run_maxima=np.quantile(maxerr,.95,axis=0).tolist(),scope="finite tolerance sampling, common nominal cassette geometry and one set of virtual channel errors per sweep; source plateau forces prescribed")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();a.output.write_text(json.dumps({label:simulate(json.loads(a.input.read_text()),tolerance_scale=scale) for label,scale in (("initial",1.0),("tightened",.5))},indent=2)+"\n")
