#!/usr/bin/env python3
"""Read saved evidence using only Python's standard library. No claim to rerun any search."""
from pathlib import Path
from itertools import combinations
import hashlib, json, math, sys, subprocess
if not __debug__: raise RuntimeError("Run without -O")
root=Path(__file__).resolve().parent
def read(name):
    for line in open(name):
        yield tuple(map(int,line.split()))
def profiles(name,k,r):
    prev=()
    for data in read(name):
        assert data>prev and len(data)==1+2*r,(name,data)
        q=data[0]
        s,n=data[1::2],data[2::2]
        assert q>s[0] and s[-1]>0 and all(a>b for a,b in zip(s,s[1:]))
        assert math.gcd(q,*s)==1 and min(n)>0 and sum(n)==k
        assert sum(a**3*b for a,b in zip(s,n))==q**3
        assert all(sum(n[:j+1])<=(q//v)**3 for j,v in enumerate(s))
        prev=data
        yield data
def levels(log,r):
    counts=[0]*4
    for line in Path(log).read_text().splitlines():
        if line.startswith("board "):continue
        a,b,c,d=line.split()
        assert int(a)==r and b=="level" and 0<=int(c)<4
        counts[int(c)]+=int(d)
    return tuple(counts)
def digest(records):
    alg=hashlib.sha256()
    for row in records:alg.update((' '.join(map(str,row))+'\n').encode())
    return alg.hexdigest()
planes=list(read("fullnet.txt"))
assert len(set(planes))==len(planes)==17
assert len({(q,tuple(sorted(set(t)))) for q,*t in planes})==15
for q,*t in planes:
    assert math.gcd(q,*t)==1 and sum(a*a for a in t)==q*q
    assert 4<=len(t)<=12 and len(set(t))<=4
anchors=list(read("tri.txt"))
assert len(set(anchors))==len(anchors)==138
assert len({(t[0],*t[2::2]) for t in anchors})==18
for q,area,*t in anchors:
    assert 0<area<q*q and math.gcd(q,*t[::2])==1
    assert sum(a**3*b for a,b in zip(t[::2],t[1::2]))<q**3
    assert 1<=len(t[::2])<=4
for k,(q,cubes) in json.loads(Path("witnesses.json").read_text()).items():
    assert len(cubes)==int(k) and sum(t[-1]**3 for t in cubes)==q**3
    for *corner,a in cubes:assert a>0 and min(corner)>=0 and max(corner)+a<=q
    for a,b in combinations(cubes,2):
        assert any(max(a[i],b[i])>=min(a[i]+a[3],b[i]+b[3]) for i in range(3))
print("Squares, triples and geometric controls passed")
cases={"47-2":(0,0,0,0),"47-3":(0,0,1,0),"47-4":(24,23,19,0),
       "47-5":(526,380,195,1),"47-6":(14656,8341,3299,0),
       "28-6":(50,22,2,0),"28-7":(353,140,2,0),"40-6":(2741,1861,589,0),
       "28-8":(2350,616,8,0),"40-7":(64218,32827,8470,0)}
for spec,n in cases.items():
    k,r=map(int,spec.split('-'))
    s=set(profiles("s"+spec+".txt",k,r))
    rem=set(profiles("rem"+spec+".txt",k,r))
    left=set(profiles("left"+spec+".txt",k,r))
    assert levels("filter"+spec+".log",r)==n
    assert left<=rem<=s and (len(s),len(rem),len(left))==(sum(n),sum(n[2:]),n[3])
    if spec=='47-6':
        scales={x[0] for x in s}
        assert (len(scales),min(scales),max(scales))==(60,11,288)
    if left:
        assert spec=="47-5" and levels("filter47-5d.log",5)==(0,0,1,0)
        assert set(profiles("rem47-5d.txt",47,5))==left
        assert Path("left47-5d.txt").stat().st_size==0
    print(spec,len(s),"profiles accounted for")
del s,rem,left
data=set()
for tag,num,hi in zip('abc',[336891,53159,87325],[408,204,256]):
    group=list(profiles("s7"+tag+".txt",47,7))
    assert len(group)==num and group[-1][0]==hi
    data.update(group)
    del group
assert len(data)==459583
others=sorted(t for t in data if t[0]!=2*t[1] or t[2]!=7)
del data
assert len(others)==429188 and (others[0][0],others[-1][0])==(14,408)
sha={name:d for d,name in map(str.split,(root/"reference"/"intermediate.sha256").read_text().splitlines())}
assert digest(others)==sha["s7.txt"]
assert levels("screen.log",7)==(145015,0,0,284173)
totals=[0]*3
previous=0
for tag,hi,n in [('724',24,(790,5400,8283)),('32',32,(4616,18376,14324)),
        ('39',39,(4954,15349,9449)),('47',47,(5730,17839,6860)),('55',55,(13790,28003,10449)),
        ('63',63,(8582,17068,3614)),('high',408,(42657,41873,6167))]:
    assert levels("q"+tag+".log",7)==n+(0,)
    trail="rem724.txt" if tag=='724' else "r"+tag+".txt"
    rem=set(profiles(trail,47,7))
    assert len(rem)==n[-1]
    assert rem.issubset(x for x in others if previous<x[0]<=hi)
    totals=[x+y for x,y in zip(totals,n)]
    previous=hi
assert totals==[81119,143908,59146] and sum(totals)==284173
print("47-7",len(others),"profiles after reduction,",totals,"after screening")
for prog,log,args in [("tree","tree",[]),("laplacian","laplacian",[]),("refine","refine",[]),("bound8","bound8",[]),("scale","regscale",["s47-6.txt"])]:
    calculated=subprocess.check_output([sys.executable,str(root/(prog+".py"))]+args)
    assert Path(log+".log").read_bytes()==calculated
print("Bound tables and scale regression passed")
