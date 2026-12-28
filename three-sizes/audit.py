#!/usr/bin/env python3
"""Separate arithmetic check for three-length cubings, standard library, no files as input.
Python 3.9+.  See E769-Specification.md. All arithmetic below is integer arithmetic.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import gcd
from pathlib import Path
import argparse
import json

LIMIT = 47
CAP = (3, 8, 45)


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def size_triples():
    """Run D, the deliberately enlarged determinant-bound enumeration."""
    found = set()
    for pivot, high in enumerate(CAP):
        cy, cz = CAP[:pivot] + CAP[pivot+1:]
        for r in range(2, high+1):
            for i, j in product(range(4), repeat=2):
                if not 1 <= i + j <= 3:
                    continue
                # Only the bound on the determinant is used. There is no
                # enumeration of the second equation in this implementation.
                for x in range(1, 1 + max(i*cz, j*cy)):
                    q = r*x
                    for k in range(1, r+1):
                        if r > 3 and i+j+r-k > 3:
                            continue
                        for y, z in solve2(i, j, k*x, q):
                            if gcd(x, gcd(y,z)) != 1:
                                continue
                            a,b,c = ((x,y,z), (y,x,z), (y,z,x))[pivot]
                            if not (0 < c < b < a and a+b <= q < 4*a and q < 9*b):
                                continue
                            if (pivot > 0 and q%a == 0) or (pivot == 2 and q%b == 0):
                                continue
                            found.add((q,(a,b,c)))
    return sorted(found)


def solve2(i,j,value,q):
    """All pairs 0 < z < y < q with i*y+j*z=value, i+j>0."""
    if j == 0:
        y, rem = divmod(value,i)
        if not rem and y < q:
            for z in range(1,y):
                yield y,z
    elif i == 0:
        z, rem = divmod(value,j)
        if not rem:
            for y in range(z+1,q):
                yield y,z
    else:
        for z in range(1,min(q, (value-1)//(i+j)+1)):
            y,rem = divmod(value-j*z, i)
            if not rem and z < y < q:
                yield y,z


def profiles(shapes):
    """Match the volume by a two-variable remainder after choosing the largest count."""
    for q, sizes in shapes:
        a,b,c = sizes
        va,vb,vc = a**3,b**3,c**3
        for u in range(1,1+(q//a)**3):
            rem = q**3-u*va
            if not vb+vc <= rem <= (LIMIT-u)*vb:
                continue
            if rem % gcd(vb,vc):
                continue
            for v in range(1, 1+min(LIMIT-1-u, (q//b)**3-u, (rem-vc)//vb)):
                w, mod = divmod(rem-v*vb,vc)
                if mod or u+v+w > min(LIMIT,(q//c)**3):
                    continue
                if q%a and q%b and w*c < q:
                    continue
                if u*a*a+v*b*b+w*c*c < 2*q*q:
                    continue
                yield q,sizes,(u,v,w)


def two_sizes():
    """Alternative to the divisibility parametrization. Q <= 8*3 = 24."""
    for q in range(2,25):
        for a in range(2,q):
            for b in range(1,min(a-1,q-a)+1):
                if gcd(a,b) != 1 or (q%a and q%b):
                    continue
                for u in range(1,1+min((q//a)**3,LIMIT-1)):
                    v,r = divmod(q**3-u*a**3,b**3)
                    if not r and v>0 and u+v <= min((q//b)**3,LIMIT):
                        yield q,(a,b),(u,v)



@lru_cache(maxsize=None)
def coverage(q, sides, counts, dim, check_sections=True):
    """Fill constant polynomial coefficients with weighted interval translates.

    At a coefficient t only cubes starting at t remain undecided. Start them
    as a whole group. Recursing on the next coefficient covers every solution.
    The full vector of unused cross-sectional areas is kept explicitly.
    """
    weights = tuple(a**(dim-1) for a in sides)
    target = q**(dim-1)
    if sum(n*s*w for n,s,w in zip(counts,sides,weights)) != target*q:
        return False
    need = [target]*q
    occupancy = [[0]*q for s in sides]
    a,b,c = weights

    def fill(t,left):
        if t == q:
            return sum(left) == 0
        cap = [n if s+t<=q else 0 for n,s in zip(left,sides)]
        wanted = need[t]
        # Match only the missing area at t. Each start costs s^(dim-1).
        for i in range(1+min(cap[0],wanted//a)):
            for j in range(1+min(cap[1],(wanted-i*a)//b)):
                k,err = divmod(wanted-i*a-j*b,c)
                if err or k>cap[2]:
                    continue
                starts = (i,j,k)
                if dim == 3 and check_sections:
                    line_data = tuple(row[t]+n for row,n in zip(occupancy,starts))
                    if not coverage(q, sides, line_data, 2):
                        continue
                for n,s,w,row in zip(starts,sides,weights,occupancy):
                    if n:
                        for h in range(t,t+s):
                            need[h] -= n*w
                            row[h] += n
                # Later deficits are nonnegative: earlier starts can only expire.
                if fill(t+1,tuple(x-y for x,y in zip(left,starts))):
                    return True
                for n,s,w,row in zip(starts,sides,weights,occupancy):
                    if n:
                        for h in range(t,t+s):
                            need[h] += n*w
                            row[h] -= n
        return False
    return fill(0,counts)


def windows(q,n,m):
    """All depth counts of n intervals of length 3, cap m."""
    def walk(j,left,u,v,prev):
        if j == q:
            if not left: yield prev
            return
        hi=min(left, m-u-v) if j+3<=q else 0
        # Future starts in any three consecutive positions total at most m.
        if left>m*((q-j)//3):return
        for x in range(hi+1):
            yield from walk(j+1,left-x,x,u,prev+[x+u+v])
    yield from walk(0,n,0,0,[])

def pairs(cap):
    b=free=0
    for val in cap:
        use=min(free,val)
        b+=use
        free=val-use
    return b

def final_three():
    cert={}
    for q,n,want in [(6,3,13),(7,6,20),(9,23,12)]:
        line=[(q-3*t)//2 for t in range(q//3+1)]
        square=[max(pairs([line[u] for u in h]) for h in windows(q,i,len(line)-1))
                for i in range((q//3)**2+1)]
        f=Counter(pairs([square[u] for u in h]) for h in windows(q,n,len(square)-1))
        cert[q]=(square,len(list(windows(q,n,len(square)-1))),max(f),want,sorted(f.items()))
    return cert


def grid(q,s,offset=(0,0,0)):
    """Grid of complete s-cubes starting at offset, inside a q-cube."""
    return [(s, tuple(a+b for a,b in zip(p,offset)))
            for p in product(range(0,q-s+1,s),repeat=3)]


def apart(t,u):
    s,L=t
    r,M=u
    return any(x+s<=y or y+r<=x for x,y in zip(L,M))


def good(q,tiles,expected):
    if any(s<=0 or any(x<0 or x+s>q for x in p) for s,p in tiles):
        return False
    if Counter(s for s,p in tiles)!=expected or sum(s**3 for s,p in tiles)!=q**3:
        return False
    return all(apart(t,u) for i,t in enumerate(tiles) for u in tiles[:i])


def exhibit(q,S,N):
    """Concrete disjoint cubes, returned as (side, lower corner)."""
    origin = (0,0,0)
    if len(S)==1:
        return grid(q,S[0])
    if (q,S)==(9,(4,3,2)):
        return [(4,origin)] + [t for t in grid(9,3) if max(t[1])>=6] + [
            t for t in grid(6,2) if max(t[1])>=4]
    if (q,S)==(12,(6,3,2)):
        return grid(12,6)[2:] + grid(6,3,(0,0,6)) + grid(6,2)
    if (q,S)==(9,(3,2)):
        return [t for t in grid(9,3) if max(t[1])>=6] + grid(6,2)
    if (q,S)==(8,(3,2)):
        return grid(6,3) + [t for t in grid(8,2) if max(t[1])>=6]
    a,b=S[:2]
    placements=grid(q,a)[-N[0]:] if q%a==0 else [(a,origin)]
    if b!=1:
        spare=[t for t in grid(q,b) if all(apart(t,u) for u in placements)]
        placements+=spare[:N[1]]
    return placements+[t for t in grid(q,1) if all(apart(t,u) for u in placements)]


def certificate(p):
    q,S,N=p
    arrangement=exhibit(*p)
    expected=Counter(dict(zip(S,N)))
    require(good(q,arrangement,expected),f"bad witness {p}")
    if len(arrangement)>1:
        # A duplicated piece of the same size maintains the histogram and
        # volume but introduces an overlap and a gap.
        for s in S:
            if expected[s]>=2:
                i,j=[h for h,t in enumerate(arrangement) if t[0]==s][:2]
                wrong=arrangement.copy()
                wrong[j]=wrong[i]
                require(not good(q,wrong,expected),"missed an overlap")
                break
    require(not good(q,arrangement[:-1],expected),"missed a hole")
    border=arrangement.copy()
    border[0]=(border[0][0],(q,0,0))
    require(not good(q,border,expected),"missed an outside tile")
    return {"profile":p,"tiles":arrangement}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json",type=Path,help="write exact profiles and coordinate certificates")
    args=parser.parse_args()
    shapes=size_triples()
    d=list(profiles(shapes))
    w=[p for p in d if coverage(*p,3,False)]
    f=[p for p in w if coverage(*p,3)]
    one=[(n,(1,),(n**3,)) for n in (1,2,3)]
    two=list(two_sizes())
    accepted=one+two+f
    certs=[certificate(p) for p in accepted]
    def counts(L):
        return sorted(set(sum(p[2]) for p in L))
    def at47(L):
        return [p for p in L if sum(p[2])==47]
    cap=final_three()
    require([(q,n[0],n[1]) for q,s,n in at47(w) if s==(3,2,1)]
            ==[(6,3,13),(7,6,20),(9,23,12)] and len(at47(w))==3, "W47")
    require(all(r[2]<r[3] for r in cap.values()),"capacity failed")
    require(47 not in counts(accepted),"47 found")
    stats=[len(x) for x in [shapes,d,w,f,at47(d),at47(w),at47(f),one,two,certs]]
    print("shapes D W F D47 W47 F47 one two certificates =",*stats)
    for L in [one,two,f,accepted]:
        print("totals",*counts(L))
    for q,(square,paths,bound,want,freq) in cap.items():
        print("capacity",q,square,paths,bound,"<",want,"histogram",freq)
    require(stats==[90528,243,54,25,14,3,0,3,12,40],"unexpected cardinality")
    if args.json:
        payload={"D":d,"W":w,"F":f,"capacities":cap,"certificates":certs,
                 "spectrum":counts(accepted)}
        args.json.write_text(json.dumps(payload,separators=(",",":"),sort_keys=True)+"\n",
                             encoding="utf-8")
    print("All geometric witnesses and malformed-input tests passed.")


if __name__=="__main__":
    main()
