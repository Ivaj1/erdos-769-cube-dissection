"""Standalone exact checks on the input tables. Run from a new output directory."""
import json
import sys
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product, permutations
from math import gcd, isqrt, lcm, prod
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
ref, older = map(Path, sys.argv[1:])
def rows(name):
    for line in (ref/name).read_text().splitlines():
        yield tuple(map(int,line.split()))

def check_triples():
    # Integer coordinates on a common grid. Enumerate ordered plane triples.
    # Use subsets of tile instances to generate the possible common lines.
    small = list(rows("fullnet.txt"))
    assert len(small)==17
    Q=lcm(*(r[0] for r in small))
    planes=[]; lines=[]
    for q,*s in small:
        p=tuple(a*(Q//q) for a in s)
        assert sum(a*a for a in p)==Q*Q
        planes.append(Counter(p))
        lines.append({v for k in range(2,len(p)+1) for v in combinations(p,k) if sum(v)==Q})
    @cache
    def cross(i,j,row):
        return min(sum(v*v for v in a+b)-s*s for a,b in product(lines[i],lines[j])
                   for s in set(row).intersection(a,b))
    found={}
    for i,j,k in product(range(len(small)),repeat=3):
        for x,y,z in product(lines[i]&lines[j],lines[j]&lines[k],lines[k]&lines[i]):
            for t in set(x).intersection(y,z):
                remain=[]
                for a,r in ((i,x+z),(j,y+x),(k,z+y)):
                    w=planes[a].copy()
                    w[t]+=1
                    w.subtract(r)
                    if min(w.values())<0:
                        break
                    remain+=list(w.elements())
                else:
                    # Residual tiles in each plane plus three lines minus
                    # two extra copies of the common tile.
                    n=remain+list(x+y+z)
                    n.remove(t); n.remove(t); n.sort(reverse=True)
                    if n[0]+n[1]>Q or sum(a**3 for a in n)>=Q**3:
                        continue
                    if any(idx>(Q//a)**3 for idx,a in enumerate(n,1)):
                        continue
                    h=min(cross(i,j,x),cross(j,k,y),cross(k,i,z))
                    if h>=Q*Q:
                        continue
                    g=gcd(Q,*n)
                    assert h%(g*g)==0
                    key=(Q//g,*(v for a,c in Counter(n).items() for v in (a//g,c)))
                    found[key]=min(found.get(key,Q*Q),h//(g*g))
    computed={(q,h,*t) for (q,*t),h in found.items()}
    assert len(computed)==138 and computed==set(rows("tri.txt"))
    starts=defaultdict(list)
    for q,h,*t in computed:
        starts[q,*t[::2]].append(sum(t[1::2]))
    assert len(starts)==18 and sorted(starts)[:2]==[(2,1),(3,1)]
    print("17 whole-plane inputs -> 138 exact triples, 18 supports")
    return {p:min(c) for p,c in starts.items()}

def scale_checks():
    # Reconstruct the old screen by alternating sums over permutations.
    @cache
    def ratios(e,T):
        z=1
        while (z+1)**2*e**e<=T**e and z<3*6**(e-1):
            z+=1
        if e>3:
            return range(1,z+1)
        basis=list(product(range(isqrt(T)+1), repeat=e))
        basis=[r for r in basis if 1<=sum(r)<=isqrt(T)]
        signed=[(p,(-1)**sum(p[i]>p[j] for i,j in combinations(range(e),2)))
                for p in permutations(range(e))]
        possible=set()
        for a in combinations(basis,e):
            if min(map(sum,a))>3 or sum(map(max,zip(*a)))**3>T*T:
                continue
            d=abs(sum(s*prod(a[i][j] for i,j in enumerate(p)) for p,s in signed))
            if d:
                possible.update(j for j in range(1,min(z,d)+1) if d%j==0)
        return possible
    S=[{1},{2,3}]
    for i in (2,3,4):
        name=f"catalog{i}.txt"
        assert (older/name).read_bytes()==(ref/name).read_bytes()
        S.append({r[0] for r in rows(name)})
    for k in (5,6):
        S.append({q*f for i in range(k) for q in S[i]
                  for f in ratios(k-i,47-(0 if i==0 else q*q if i==1 else 4))})
    assert list(map(len,S[:6]))==[1,2,6,14,44,298]
    assert max(S[5])==540 and max(S[6])==1620
    cuts=[15,480,600,900,1200,1620]
    bands=[sum(a<i<=b for i in S[6]) for a,b in zip(cuts,cuts[1:])]
    assert bands==[465,73,110,34,12]
    actual={v[0] for v in rows("s47-6.txt")}
    assert actual<=S[6] and (min(actual),max(actual),len(actual))==(11,288,60)
    print("Old prefilter 16..1620:",bands,sum(bands),"/ six-label output: 60 scales 11..288")

def global_bound(starts):
    # Consume the small graph maxima, independently maximizing over all
    # paths of possible decreases in the number of nonintegral pieces.
    H={4:2,5:8,6:13,7:24,8:40,9:69,10:130,11:210}
    for fname in ["laplacian.log"]:
        import ast
        for line in (ref/fname).read_text().splitlines()[:7]:
            i,data=line.split(" ",1)
            assert H[int(i)]==max(h for _,h in ast.literal_eval(data))
    def extend(n):
        dp=[0]*(n+1); dp[n]=1
        for r in range(n,0,-1):
            dp[r-1]=max(dp[r-1],dp[r])
            for m,f in H.items():
                if m**3<=r*r:
                    dp[r-m]=max(dp[r-m],dp[r]*f)
        return dp[0]
    a=max(2*p[0]*extend(40-n) for p,n in starts.items() if n<=40)
    b=max((p[0]*extend(47-n),p[0],n) for p,n in starts.items() if p[0]!=2)
    assert (a,b,extend(37))==(540800,(4792320,4,10),1198080)
    print("Grid bounds from graph maxima:",a,b, "F(37) =",extend(37))

def controls():
    # Explicitly paint every unit cell, without a pairwise separation test.
    def tile(q,p):
        cells=bytearray(q**3)
        for x,y,z,s in p:
            if not (s>0 and 0<=x<=q-s and 0<=y<=q-s and 0<=z<=q-s):return False
            for j,k in product(range(y,y+s),range(z,z+s)):
                i=x+q*(j+q*k)
                if any(cells[i:i+s]):return False
                cells[i:i+s]=b'\1'*s
        return all(cells)
    cases={int(k):v for k,v in json.loads((ref/'witnesses.json').read_text()).items()}
    good=[]
    for k,(q,p) in sorted(cases.items()):
        assert k==len(p) and tile(q,p)
        if k>=28:
            n=Counter(s for _,_,_,s in p)
            good.append(" ".join(map(str,[q]+[j for s in sorted(n,reverse=True) for j in (s,n[s])])))
    q,p=cases[8]
    for broken in (p[:-1],p[:-1]+[p[0]],p[:-1]+[[0,0,q,1]]):
        assert not tile(q,broken)
    assert len(good)==13 and {45,46}<=cases.keys()
    assert [min(k for k in cases if k%7==j) for j in range(7)]==[49,1,51,38,39,54,20]
    Path("positive").write_text("\n".join(good)+"\n")
    print("Unit-cell controls:",len(cases),"placements, 3 invalid cases, 13 positive filter inputs")

starts=check_triples()
scale_checks()
global_bound(starts)
controls()
