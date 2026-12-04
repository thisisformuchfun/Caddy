"""Draw the proposed measurement geometry directly from its calibrated axes, dimensions in mm."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from transducer import STRUTS,pad_to_cassette
colors=["#235f50"]*3+["#bf782e"]*2+["#687a92"]
fig,axs=plt.subplots(1,2,figsize=(10.6,4.0),layout="constrained")
for k,(a,(i,j),title) in enumerate(zip(axs,[(0,1),(1,2)],["Plan from above","Front elevation"])):
    for sgn,side in [(1,"L"),(-1,"R")]:
        origin=np.array([-.174,.320*sgn,-.474]);pad=origin+pad_to_cassette(side)
        base=origin+np.array([0,0,-.22])
        if k==0:
            from matplotlib.patches import Rectangle
            a.add_patch(Rectangle((origin[0]*1000-350,origin[1]*1000-301),700,602,facecolor="#e6e9dd",edgecolor="#b5bfb2",lw=.8))
        a.plot(1000*np.array([origin[i],pad[i]]),1000*np.array([origin[j],pad[j]]),color="#aeb6b2",ls="--");a.scatter(pad[i]*1000,pad[j]*1000,marker="D",s=28,c="black",zorder=4)
        for idx,(_,points,u) in enumerate(STRUTS):
            v=np.array(u);p=origin+points;e=p-v*.115
            a.plot([p[i]*1000,e[i]*1000],[p[j]*1000,e[j]*1000],c=colors[idx],lw=3)
            a.scatter([p[i]*1000],[p[j]*1000],s=24,facecolor="white",edgecolors=colors[idx],zorder=3)
    a.set_title(title,loc="left");a.axis("equal");a.grid(alpha=.2);a.set_xlabel(("X","Y")[k]+" (mm)");a.set_ylabel(("Y","Z")[k]+" (mm)")
fig.legend(handles=[Line2D([0],[0],color=c,lw=3,label=n) for c,n in zip([colors[0],colors[3],colors[5],"#151515"],["Vertical","Lateral","Longitudinal","Receiver pad datum"])],loc="outside lower center",ncol=4,frameon=False)
fig.savefig(Path(__file__).with_name("measurement-layout.png"),dpi=180)
