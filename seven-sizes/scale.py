#!/usr/bin/env python3
"""Regression against the older prefix bound. No part is used to generate profiles."""
from math import gcd,isqrt
from itertools import product,combinations
from pathlib import Path
import hashlib,sys
def det(rows):
    if len(rows)==1:return rows[0][0]
    return sum((-1)**i * a * det(tuple(r[:i]+r[i+1:] for r in rows[1:])) for i,a in enumerate(rows[0]))
def multipliers(T,e):
    cap=min(3*6**(e-1),isqrt(T**e//e**e))
    if e>=4:return set(range(1,cap+1))
    rows=[v for v in product(range(isqrt(T)+1),repeat=e) if 0<sum(v)<=isqrt(T)]
    ds=set()
    for chosen in combinations(rows,e):
        if min(map(sum,chosen))>3:continue
        if sum(map(max,zip(*chosen)))**3>T*T:continue
        d=abs(det(chosen))
        if d:ds.add(d)
    return {f for f in range(1,cap+1) if any(d%f==0 for d in ds)}
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    S=[{1},{2,3}]
    digests=["bdff2d791cb12d248464ab95a790ea30a5f8cacdcac9a98e1a00d7df132b487d","276b86d0701768bca8fad4179563b1d8b6f638841d5800a94d38d8c98fe62868","84c82613bf8611fa5252cf585d6a8e982a363d85da0f3116aee572bea5a6563b"]
    for i,d in enumerate(digests,2):
        data=Path(f'catalog{i}.txt').read_bytes()
        assert hashlib.sha256(data).hexdigest()==d
        S.append({int(x.split()[0]) for x in data.splitlines()})
    print('prefix scale counts',list(map(len,S)))
    assert list(map(len,S))==[1,2,6,14,44]
    for e in range(1,4):print('D',43,e,sorted(multipliers(43,e)))
    # If exactly one side was selected in the first batch, a proper square grid
    # requires q^2 copies. With any nonempty prefix the first plane costs >=4.
    cache={}
    for k in (5,6):
        sk=set()
        for j in range(k):
            for q in S[j]:
                T=47 if j==0 else 47-q*q if j==1 else 43
                key=T,k-j
                if key not in cache:cache[key]=multipliers(*key)
                sk.update(q*f for f in cache[key])
        S.append(sk)
    print('U5',len(S[5]),max(S[5]))
    print('U6 in 16..1620',sum(16<=q<=1620 for q in S[6]),max(S[6]))
    print('bands',[sum(a<=q<=b for q in S[6]) for a,b in [(16,480),(481,600),(601,900),(901,1200),(1201,1620)]])
    if len(sys.argv)>1:
        scales={int(x.split()[0]) for x in open(sys.argv[1])}
        print('six-length candidate scales',len(scales),min(scales),max(scales))
        print('candidate scales outside regression',sorted(scales-S[6]))
if __name__=='__main__':main()
