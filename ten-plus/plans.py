from multi2 import *
from math import lcm
for Q in sorted(set(q for q,_ in read("tight12.txt")) | {q//2 for q,r in read("tight12.txt")if q%2==0}):
  for d in range(2,Q+1):
    if Q%d:continue
    q=Q//d
    L=max(28,caplim(q))
    D={}
    for v,c,w in forms(d,q,Q-1,L):
        y=tuple(sorted(v.items()))
        D[y]=min(c,D.get(y,c))
    print(Q,d,L,len(D))
    for y,c in sorted(D.items()):
        w=sum(F(n,s)for s,n in y)
        print(c,w.numerator,w.denominator,len(y),*(x for p in y for x in p))
