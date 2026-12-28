"""Compare both supplied post-inventory routes, then cover their difference."""
from collections import defaultdict
import gzip
from pathlib import Path
from streams import cases, index, run
from census import ids,idx
if not __debug__:raise RuntimeError("Assertions required")
def unpack(name):
    raw=gzip.decompress(Path("streams",name+".gz").read_bytes())
    assert len(raw)%38==0
    records=set(raw[i:i+38] for i in range(0,len(raw),38))
    assert len(records)*38==len(raw)
    return records
primary=defaultdict(set)
mixed=defaultdict(set)
for item in ids:
    rows=unpack('p'+item)
    v=primary[int(idx(item))]
    assert not (rows&v)
    v.update(rows)
for item in cases():
    mixed[index(item)].update(unpack(item))
assert set(primary)==set(mixed)=={3,4,8,9,14,15,18}
print("family primary mixed primary_only after_one after_two after_three")
tot=[0]*6
for j in sorted(primary):
    # These are necessary-test streams. They need not contain one another.
    raw=b''.join(sorted(primary[j]-mixed[j]))
    counts=[len(primary[j]),len(mixed[j]),len(raw)//38]
    assert int(run(['./verify','47','9',str(j)],raw).split()[0])==counts[-1]
    for u,v in [('300','45'),('20000','200'),('350000','900')]:
        raw=run(['./layer',str(j),u,v],raw)
        assert len(raw)%38==0
        counts.append(len(raw)//38)
    assert not raw
    print(j,*counts,flush=True)
    tot=[a+b for a,b in zip(tot,counts)]
print('sum',*tot)
print('distinct across families',len(set.union(*primary.values())),len(set.union(*mixed.values())))
assert tot[:3]==[98708,160857,2983]
assert len(set.union(*primary.values()))==89089
