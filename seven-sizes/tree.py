#!/usr/bin/env python3
"""Absolute scale bound proved using the three selected sections. Exact arithmetic."""
from math import comb
from pathlib import Path
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    h={4:2}
    for m in range(5,14):
        h[m]=max(min(comb(m,a),(2*m)**a//((a+1)*a**a)) for a in range(1,1+m//2))
    bounds=[1]*8
    for n in range(8,48):
        bounds.append(max(h[m]*max(bounds[:n-m+1]) for m in h if m**3<=n*n))
    assert bounds[47]==407347200
    print('H',h)
    rows=[]
    for line in Path('tri.txt').read_text().splitlines():
        q,area,*x=map(int,line.split())
        rows.append((q,sum(x[1::2]),tuple(x[::2])))
    def scale(k,remove_halves=False):
        ans=[]
        for q,a,sides in rows:
            if a>k:continue
            if remove_halves and q==2:continue
            ans.append((q*bounds[k-a],q,a,sides))
        return max(ans)
    for k in (40,47):print('direct',k,scale(k))
    print('uniform halves',2*scale(40)[0])
    x=scale(47,True)
    y=max(x[0],2*scale(40)[0])
    print('other anchors',x)
    print('all scales',y)
    print('max prime multiplier bound',max(h[m] for m in h if m**3<=40**2))
if __name__=='__main__':main()
