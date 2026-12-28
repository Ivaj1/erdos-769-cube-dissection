"""Resolve the larger search of rank placements by nonnegative cone slicing."""
from duration import cones
from collections import Counter
from pathlib import Path
import sys
if not __debug__:raise RuntimeError("Assertions required")
stat=Counter()
def masks(v):return tuple(sorted(set(v)-{0}))
with open(sys.argv[1]) as lines:
    for line in lines:
        a,*z=map(int,line.split())
        assert len(z)==12 and 0<=a<=6
        X,Y=sorted((masks(z[:6]),masks(z[6:])))
        gens=cones(6,X,Y)
        vectors=[tuple(g[j] for g in gens) for j in range(6)]
        if any(not any(v)for v in vectors):
            stat['zero']+=1;continue
        if set(vectors[:a])&set(vectors[a:]):
            stat['residue']+=1;continue
        assert len(gens)==1, (a,X,Y,gens)
        g=gens[0]
        assert sorted(g[:6])==[1]*5+[2] and max(g[6:])==3
        stat['pattern']+=1
print('paired endpoint ranks',sum(stat.values()),sorted(stat.items()))
ref=Path(sys.argv[2])
assigned=set()
for line in Path(sys.argv[1]).read_text().splitlines():
    r=tuple(map(int,line.split()))
    assigned.add(r)
assert len(assigned)==sum(stat.values())==2516 and stat['pattern']==480
data=(ref/'reference/pairs6.txt').read_text().splitlines()
pos=0
for i,line in enumerate((ref/'logs/pairs6.log').read_text().splitlines()):
    count=int(line.split()[2])
    for s in data[pos:pos+count]:
        row=tuple(map(int,s.split()))
        nx=row[0];ny=row[1+nx]
        assert 1<=nx<=6 and 1<=ny<=6 and row[-2:]==(6,3)
        x=row[1:1+nx]+(0,)*(6-nx)
        y=row[2+nx:-2]+(0,)*(6-ny)
        assert (i,*x,*y) in assigned
    pos+=count
assert pos==len(data)==220
print('All 220 retained order pairs occur in the broader placement test.')
