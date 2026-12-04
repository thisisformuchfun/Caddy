"""Size reversible measurement struts to each receiver-pad wrench. SI units."""
from pathlib import Path
import argparse
import csv
import json
import numpy as np

# Fixed attachment points on each moving, offboard reaction cassette.
# Axis points from base to the link's measured end, in waist coordinates.
STRUTS = (
    ("front_vertical", (.30, 0, 0), (0, 0, 1)),
    ("rear_left_vertical", (-.30, .22, 0), (0, 0, 1)),
    ("rear_right_vertical", (-.30, -.22, 0), (0, 0, 1)),
    ("forward_lateral", (.25, 0, -.07), (0, 1, 0)),
    ("rear_lateral", (-.25, 0, -.07), (0, 1, 0)),
    ("longitudinal", (0, 0, -.14), (1, 0, 0)),
)
FS_N = 1000 * 9.80665
def matrix():
    return np.column_stack([np.r_[u, np.cross(p, u)] for _,p,u in STRUTS])
def pad_to_cassette(side):
    s = {"L":1, "R":-1}[side]
    # Pad at (-174,+/-145,+46); cassette at (-174,+/-320,-474) mm.
    return np.array((0., -.175*s, .520))
def strut_forces(side, wrench):
    force, moment = wrench[:3], wrench[3:]
    target = np.r_[force, moment+np.cross(pad_to_cassette(side),force)]
    return np.linalg.solve(matrix(), target)
def pad_wrench(side, readings):
    total = matrix() @ readings
    return np.r_[total[:3], total[3:]-np.cross(pad_to_cassette(side),total[:3])]
def size(path):
    output=[]
    with path.open() as fp:
        for row in csv.DictReader(fp):
            w=np.array([float(row["pad_"+k]) for k in ("X_N","Y_N","Z_N","Mx_Nm","My_Nm","Mz_Nm")])
            values=strut_forces(row["pad"],w)
            assert np.max(np.abs(pad_wrench(row["pad"],values)-w)) < 1e-7
            v=abs(values).max()
            output.append(dict(pose=row["pose"],left_share=float(row["left_share"]),pad=row["pad"],
                force_and_moment_SI=w.tolist(), axial_N=dict(zip([i[0] for i in STRUTS],values.tolist())),
                max_N=float(v),fraction_of_FS=float(v/FS_N),inside_80pct=bool(v<=.8*FS_N)))
    if not output:raise ValueError("empty force table")
    M=matrix().copy();M[3:]/=.25
    return dict(source=path.name,rows=output,dimensionless_condition_number=float(np.linalg.cond(M)),
                healthy_rank=int(np.linalg.matrix_rank(M)),
                one_channel_loss_ranks=[int(np.linalg.matrix_rank(np.delete(M,k,axis=1))) for k in range(6)],
                capacity_N=FS_N,headroom_gate_N=.8*FS_N,
                worst=max(output,key=lambda r:r["max_N"]), all_inside=all(r["inside_80pct"] for r in output))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("loads",type=Path);ap.add_argument("output",type=Path)
    a=ap.parse_args();a.output.write_text(json.dumps(size(a.loads),indent=2)+"\n")
