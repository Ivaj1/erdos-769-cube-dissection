#!/usr/bin/env python3
"""Independent small-board checks. Cubes use half-open integer coordinates."""
from itertools import product,combinations_with_replacement
from collections import Counter
import json
def check(ok,why):
    if not ok: raise ValueError(why)
def inventories(q,total=47):
    # Replacing a unit by side s costs s^3-1 in excess volume.
    def walk(s,t,extra,acc):
        if s==1:
            if extra==0 and t>=0:
                yield (t,)+acc
            return
        if extra>t*(s**3-1):return
        for n in range(1+min(t,(q//s)**3-total+t,extra//(s**3-1))):
            yield from walk(s-1,t-n,extra-n*(s**3-1),(n,)+acc)
    if q**3>=total:yield from walk(q-1,total,q**3-total,())
def sparse(n):return {i:v for i,v in enumerate(n,1) if v}
def hits(q,s,p):
    return sum(1<<(x+q*y+q*q*z) for x,y,z in product(*(range(v,v+s) for v in p)))
def regress():
    for q in range(1,9):
        r=[sparse(n) for n in inventories(q) if len(sparse(n))>=4 and sum(sorted(sparse(n))[-2:])<=q]
        print(q,r)
        if q<=6:check(not r,'small boards')
        if q==7:check(r==[{1:29,2:11,3:6,4:1}],'Q7')
        if q==8:
            check(sorted((d[4],d[3],d[2],d[1]) for d in r)==[(i,2,59-9*i,8*i-14) for i in range(2,7)],'Q8')
            # In each parity class a 4-cube uses 8 slots. A 3-cube uses at least one.
            # In its own lower-corner parity, it uses 8.
            for d in sorted(r,key=lambda x:x[4]):
                print("Q8 parity upper for side 2",d[4],64-8*d[4]-9,"need",d[2])
    q=7
    masks=[sum(1<<(x+q*y+q*q*z) for x,y,z in product(*(range(v,q,2) for v in p)))
          for p in product(range(2),repeat=3)]
    def test(o):
        used=hits(q,4,o)
        doubles=[hits(q,2,p) for p in product(range(6),repeat=3) if not hits(q,2,p)&used]
        inside=[hits(q,3,p) for p in product(range(5),repeat=3) if not hits(q,3,p)&used]
        def extend(j,live,left):
            if not left:
                avail=0
                for d in doubles:
                    if not d&live:avail|=d
                yield min((m&avail).bit_count() for m in masks)
                return
            for i in range(j,len(inside)-left+1):
                if not live&inside[i]:
                    yield from extend(i+1,live|inside[i],left-1)
        return Counter(extend(0,used,6))
    for o,amount,bound in zip(combinations_with_replacement(range(2),3),
                        [45904,1656,0,0],[7,4,-1,-1]):
        freq=test(o)
        print(o,sum(freq.values()),sorted(freq.items()))
        check(sum(freq.values())==amount and max(freq,default=-1)==bound,'Q7 sets')
if __name__=="__main__":regress()