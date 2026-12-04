"""Rebuild original retention primitives independently and compare all names, volumes and coordinates to the integration ledger."""
from pathlib import Path
import sys,json
import retention
P=Path(__file__).resolve().parent
def main():
    solids=retention.geometry()
    if len(sys.argv)>1:ledger=Path(sys.argv[1])
    else:ledger=P/'retention-fixture.json'
    records={r['name']:r for r in json.loads(ledger.read_text())['rows']}
    vols=[];coords=[]
    for n,(s,den,b) in solids.items():
        r=records[n];vols.append(abs(s.Volume()-r['volume_mm3']))
        coords.extend(abs(v-c*1000) for v,c in zip(s.Center().toTuple(),r['c_m']))
    assert max(vols)<1e-5 and max(coords)<1e-6
    result=dict(parts=len(solids),max_delta_volume_mm3=max(vols),max_delta_center_mm=max(coords),standalone_total_kg=sum(s.Volume()*rho*1e-9 for s,rho,_ in solids.values()))
    print(json.dumps(result))
if __name__=='__main__':main()
