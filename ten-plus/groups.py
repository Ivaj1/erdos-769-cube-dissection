"""Reattach positioned initial families to the antipodal cases."""
import sys
from collections import defaultdict
A=defaultdict(list)
for line in open("tri.txt"):
 q,b,*z=map(int,line.split())
 A[q,tuple(z[::2])].append(z[1::2])
S=sorted(A)
for line in sys.stdin:
 K,Q,idx,*z=map(int,line.split())
 if idx<19:
    print(line,end='')
    continue
 v=dict(zip(z[::2],z[1::2]))
 for j,(q,s) in enumerate(S,1):
    if Q%q:continue
    if any(all(v.get(y*Q//q,0)>=n for y,n in zip(s,m))for m in A[q,s]):
        print(K,Q,j,*z)
