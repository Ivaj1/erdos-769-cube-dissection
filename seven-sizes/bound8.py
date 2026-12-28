#!/usr/bin/env python3
"""A first upper bound at eight labels. Uses only strict prefixes of completed searches."""
import re
from math import isqrt
from itertools import product,combinations
from functools import lru_cache
from pathlib import Path
@lru_cache(None)
def tables(e):
    def determinant(M):
        if e==2:
            (a,b),(c,d)=M
            return a*d-b*c
        (a,b,c),(d,f,g),(h,i,j)=M
        return a*(f*j-g*i)+b*(g*h-d*j)+c*(d*i-f*h)
    rows=[row for row in product(range(7),repeat=e) if 0<sum(row)<=6]
    out=[0]*48
    for M in combinations(rows,e):
        if min(map(sum,M))>3:continue
        d=abs(determinant(M))
        if not d:continue
        m=sum(map(max,zip(*M)))
        if m**3>47**2:continue
        t=isqrt(m**3-1)+1
        for row in M:
            h=sum(row)
            t=max(t,h*h+(isqrt((m-h)**3-1)+1 if h<m else 0))
        for a,b in combinations(M,2):
            if all(x*y==0 for x,y in zip(a,b)):t=max(t,sum(a)**2+sum(b)**2)
        if t<=47:out[t]=max(d,out[t])
    return out
def local(T,e):
    cap=min(3*6**(e-1),isqrt(T**e//e**e))
    if e in (2,3):cap=min(cap,max(tables(e)[:T+1]))
    return cap
def upper(K,target,certificates):
    allcases=[]
    for src,end in certificates:
        for line in Path(src).read_text().splitlines():
            if not line.startswith("anchor "):continue
            base=list(map(int,re.search(r"\(([\d,]+),\)",line)[1].split(',')))
            old=len(base)-1
            floor=int(re.search(r" count (\d+)",line)[1])
            # For 47 and a nonuniform seed the final guard is automatic on every extension.
            if K==47:
                assert old>=2 and 4*base[1]>base[0] and 9*base[2]>base[0]
                end=8
            q={int(j):int(u) for j,u in re.findall(r" (\d+)=\d+/(\d+)",line) if int(j)<end}
            assert q[old]==base[0]
            for j in range(end,target+1):
                q[j]=max(q[i]*local(K-floor-(i-old),j-i) for i in range(old,j))
            allcases.append((q[target],base,floor,q))
    best=max(allcases,key=lambda t:t[0])
    print("K",K,"labels",target,"largest relaxed upper bound",best)
    return best[0]
if __name__=="__main__":
    print("extra determinant checks",[(t,local(t,2),local(t,3)) for t in (28,29,30,31,32,33,34,35,36,37,38,39,40)])
    non=upper(47,8,[("g7"+c+".log",7) for c in "abc"])
    halves=2*upper(40,7,[("g40-6.log",6)])
    thirds=3*upper(28,8,[("g28-7.log",7)])
    print("eight-label Q at most",max(non,halves,thirds))
