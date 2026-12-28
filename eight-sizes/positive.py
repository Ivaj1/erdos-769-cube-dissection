"""A positive generator test and eight-size schedules with exact geometry."""
from itertools import product
from collections import Counter
from pathlib import Path
from subprocess import run,PIPE
import struct,sys
sys.path.insert(0,"prior")
from controls import fill,verify,bisect
import json
def profile(q,cubes):
    verify(q,cubes,len(cubes))
    v=Counter(s for x,y,z,s in cubes)
    return (q,)+sum(((t,v[t]) for t in sorted(v,reverse=True)),())
def pack(p):
    return struct.pack(f"<{len(p)}H",*p)
def main():
    for a in range(2,1001):assert 1000003%a
    controls={}
    # A nonintegral six-square section has both residues mod three.
    big=[(*u,3) for u in product((0,3),repeat=3) if any(u)]
    p=fill(6,big+[(0,0,0,2)])
    assert len(p)==27
    q,p=bisect(6,p)
    rec=profile(q,p);assert len(p)==34 and len(rec)==9
    res=run(["./fast","34","4","1","1"],stdout=PIPE,check=True)
    assert rec in list(struct.iter_unpack("<9H",res.stdout))
    print("Generated",rec)
    controls["34"]=[q,p]
    from fractions import Fraction
    from math import ceil
    signed=set()
    for v in open("rank.txt"):
        m,f,*r=map(int,v.split())
        signed.add((m,f,tuple(sorted(r))))
    table={(m,f):h for m,f,h in (map(int,v.split()) for v in open("dual.txt"))}
    lifts={(m,f):lo for c,m,f,lo in (map(int,v.split()) for v in open("lifts.txt")) if c==1}
    passed=[]
    for v in open("prior/reference/fullnet.txt"):
        f,*r=map(int,v.split())
        m=len(r)
        cost=ceil(sum(Fraction(f,t) for t in r))
        if m>10 or cost>37:continue
        assert (m,f,tuple(sorted(r))) in signed
        assert (m,f) in table and lifts[m,f]<=cost
        passed.append((m,f))
    assert {m for m,f in passed}=={4,6,7,8,9,10}
    print("Tested full squares",passed)
    q=3
    p=fill(3,[(0,0,0,2)])
    for _ in range(3):q,p=bisect(q,p)
    rec=profile(q,p)
    assert len(p)==41 and len(rec)==11
    res=run(["./fast","41","5","3","3"],stdout=PIPE,check=True)
    assert rec in list(struct.iter_unpack("<11H",res.stdout))
    print("Generated",rec)
    controls["41"]=[q,p]
    # Each test has a set of three selected planes from the short list.
    # The exact schedule has at most 47 active squares, with few per label.
    for seed in (3,4):
        if seed==3:
            q=3;p=fill(3,[(0,0,0,2)])
        else:
            q=4;p=fill(4,[(*r,2) for r in product((0,2),repeat=3) if r[0] or r[1]])
        for _ in range(6):q,p=bisect(q,p)
        rec=profile(q,p);assert len(rec)==17
        controls[str(len(p))]=[q,p]
        # The inputs here are genuine complete cubings. No nominal 47-piece
        # bound may be used in the positive scheduling run.
        for name in ("sim2","bigger"):
            result=run(["./"+name,str(seed),"20000","300"],input=pack(rec),stdout=PIPE,check=True)
            assert result.stdout==pack(rec)
        print("Schedules",len(p),rec)
    Path("positives.json").write_text(json.dumps(controls,separators=(",",":"))+"\n")
if __name__=="__main__":main()
