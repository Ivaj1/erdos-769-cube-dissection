#!/usr/bin/env python3
"""Verify the improved bound using the nonuniform initial sets and the batch table."""
from bound8 import local
from pathlib import Path
import re
if not __debug__:raise RuntimeError('Assertions required')
seen=set()
e=None
for line in Path('basis.log').read_text().splitlines():
    t=line.split()
    if line.startswith("e 5"):
        assert int(t[-1])<=108
        seen.add(tuple(map(int,t[5:10])))
    elif line.startswith("e "):
        e=int(t[1])
        assert (int(t[3]),int(t[-1]))=={2:(33,6),3:(34,18),4:(35,36)}[e]
        assert int(t[-3])<=2*int(t[-1])
        seen.add(e)
    elif line.startswith("det "):continue
    else:
        d,num,prim,area,ok=map(int,t)
        assert e and ok==0 and num>=prim>=area
assert seen=={2,3,4,(3,2,2,2,1),(2,2,2,2,2)}
allcases=[]
for f in 'abc':
    for s in Path('g7'+f+'.log').read_text().splitlines():
        if not s.startswith("anchor "):continue
        base=tuple(map(int,re.search(r"\(([\d,]+),\)",s)[1].split(',')))
        floor=int(re.search(r" count (\d+)",s)[1])
        q={int(j):int(u) for j,u in re.findall(r" (\d+)=\d+/(\d+)",s)}
        assert q[len(base)-1]==base[0] and 4*base[1]>base[0] and 9*base[2]>base[0]
        caps=[]
        for i,j in sorted(q.items()):
            t,e=47-floor-(i+1-len(base)),8-i
            d=local(t,e)
            if base==(4,2,1):
                assert t==31+e
                d=min(d,{2:6,3:18,4:36,5:108}.get(e,d))
            caps.append(j*d)
        print(base,caps)
        allcases.append(max(caps))
assert len(allcases)==16 and max(allcases)==1296
print("Q for eight lengths after uniform exclusions",max(allcases))
