from high import *
from pathlib import Path
pre=set(open("before-supports.txt"))
new=list(open("supports.txt"))
delta=[s for s in new if s not in pre]
d={}
for s in delta:
    k,q,i,h,u,P,W=parse(s)
    if sum(sorted(u.elements(),reverse=True)[:2])>q:continue
    assert W[-1]<=48
    d[s.strip()]=q
print(len(pre),len(new),len(delta),len(d))
for s in pending("g96-9-pend.txt"):d[s]=96
with open("correction.txt","w")as f:
    for s in sorted(d,key=lambda s:(d[s],s)):print(s,file=f)
