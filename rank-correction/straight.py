#!/usr/bin/env python3
"""Real-line alternative for E769. No path rank or input files.
Compute finite candidates from the two possible projected line ranks.
Then screen deficient ranks of the complete line vectors. Python 3.10+.
"""
import json
from itertools import product
from math import gcd,isqrt
from pathlib import Path
from collections import Counter

CAP=(3,8,45)
LIMIT=47

def require(test,msg):
    if not test:
        raise ValueError(msg)

def insert(pos,x,y,z):
    return ((x,y,z),(y,x,z),(y,z,x))[pos]

def valid_shape(pos,q,s):
    a,b,c=s
    return (0<c<b<a and a+b<=q<4*a and q<9*b
            and q%s[pos]==0 and all(q%t for t in s[:pos]) and gcd(*s)==1)

def valid(q,s,n):
    return (min(n)>0 and sum(n)<=LIMIT
            and sum(j*t**3 for t,j in zip(s,n))==q**3
            and all(sum(n[:i+1])<=(q//t)**3 for i,t in enumerate(s))
            and sum(j*t*t for t,j in zip(s,n))>=2*q*q
            and (q%s[0]==0 or q%s[1]==0 or n[2]*s[2]>=q))

def parameters():
    for pos,m in enumerate(CAP):
        for r in range(2,m+1):
            for count in (1,2,3):
                for i in range(count+1):
                    for k in range(1,r+1):
                        if r<=3 or count+r-k<=3:
                            yield pos,r,i,count-i,k

def rank_two():
    # A second geometric line exists in this branch. No such requirement
    # will be applied to rank_one. Formal pairs form a superset.
    shapes=set()
    for pos,r,i,j,k in parameters():
        my,mz=CAP[:pos]+CAP[pos+1:]
        for u,v in product(range(my+1),range(mz+1)):
            det=i*v-j*u
            if det==0:
                continue
            for h in range(1,r+1):
                y=k*v-j*h
                z=i*h-k*u
                if z*det<=0 or (y-z)*det<=0:
                    continue
                g=gcd(det,y,z)
                x=abs(det)//g
                sizes=insert(pos,x,abs(y)//g,abs(z)//g)
                if valid_shape(pos,r*x,sizes):
                    shapes.add((r*x,sizes))
    out=set()
    for q,s in shapes:
        a,b,c=s
        for na in range(1,(q//a)**3+1):
            for nb in range(1,min(46-na,(q//b)**3-na)+1):
                nc,rem=divmod(q**3-na*a**3-nb*b**3,c**3)
                if not rem and valid(q,s,(na,nb,nc)):
                    out.add((q,s,(na,nb,nc)))
    return out

def rank_one():
    # Ray (i,j) positive and primitive, i+j<=3. Integrated line counts
    # give Y^2/Z^2=i*nZ/(j*nY). Rationality is proved by Dehn additivity.
    out=set()
    for i,j in [(1,1),(1,2),(2,1)]:
        cases=[(pos,r,k) for pos,r,I,J,k in parameters() if (I,J)==(i,j)]
        for ny in range(1,LIMIT-1):
            for nz in range(1,LIMIT-ny):
                num,den=i*nz,j*ny
                g=gcd(num,den)
                num,den=num//g,den//g
                a,b=isqrt(num),isqrt(den)
                if a<=b or a*a!=num or b*b!=den:
                    continue
                for pos,r,k in cases:
                    t=i*a+j*b
                    common=gcd(t,k)
                    x=t//common
                    y,z=a*(k//common),b*(k//common)
                    sizes=insert(pos,x,y,z)
                    q=r*x
                    if valid_shape(pos,q,sizes):
                        nx,rem=divmod(q**3-ny*y**3-nz*z**3,x**3)
                        n=insert(pos,nx,ny,nz)
                        if not rem and valid(q,sizes,n):
                            out.add((q,sizes,n))
    return out

def two_sizes():
    out=set()
    for x,r in product(range(1,4),range(2,9)):
        q=r*x
        for y in range(1,q-x+1):
            if x==y or gcd(x,y)!=1:continue
            for t in range(1,46//x**3+1):
                nx=r**3-t*y**3
                ny=t*x**3
                s,n=tuple(zip(*sorted([(x,nx),(y,ny)],reverse=True)))
                if valid(q,s,n):
                    out.add((q,s,n))
    return out

def all_rows(q,s,n):
    choices=[range(1+min(q//a,i)) for a,i in zip(s,n)]
    return [h for h in product(*choices) if sum(a*i for a,i in zip(s,h))==q]

def lines(q,s,n):
    # For 2 sides deficiency means a singleton. For 3 sides group rows
    # by the signed primitive direction from the rational centroid.
    rows=all_rows(q,s,n)
    mean=[a*a*i for a,i in zip(s,n)]   # numerator, denominator q^2
    directions={}
    single=[]
    for h in rows:
        v=tuple(i*q*q-x for i,x in zip(h,mean))
        g=gcd(*v)
        if not g:
            single.append(h)
        else:
            directions.setdefault(tuple(x//g for x in v),[]).append(h)
    if single:
        yield tuple(single)
    if len(s)==3:
        for v in directions:
            neg=tuple(-x for x in v)
            if neg in directions and v<neg:
                yield tuple(sorted(single+directions[v]+directions[neg]))

def reason(q,s,n,L):
    for k,a in enumerate(s):
        if all(a*h[k] in (0,q) for h in L):
            return "monochrome fibres"
    for k,a in enumerate(s):
        factor=gcd(*(h[k] for h in L))
        if factor==0 or n[k]%factor!=0:
            return "residue divisibility"
    # A plane intersects q parallel test lines. Their added counts are
    # multiples of the corresponding side, with plane counts bounded by n.
    seen={(0,)*len(s)}
    for t in range(q):
        seen={tuple(a+b for a,b in zip(w,h)) for w in seen for h in L}
    possible=[w for w in seen if all(x%a==0 and x<=a*j for x,a,j in zip(w,s,n))]
    if any(not any(w[k] for w in possible) for k in range(len(s))):
        return "missing plane"
    # Two A pieces separate on some axis. A plane cutting exactly one
    # cannot contain any C if every line sees A iff it sees C.
    if len(s)==3 and n[0]==2 and all(bool(h[0])==bool(h[2]) for h in L):
        return "isolated square"
    return "witness required"

def deficiency(P):
    return [(p,L,reason(*p,L)) for p in sorted(P) for L in lines(*p)]

def main():
    one=rank_one()
    two=rank_two()
    P2=two_sizes()
    P3=one | two
    output={"one":sorted(one),"two":sorted(two),"P2":sorted(P2),
            "deficient2":deficiency(P2),"deficient3":deficiency(P3)}
    print("Projected rank two generator",len(two),"rank one generator",len(one),
          "rank one outside rank two",len(one-two))
    print("rank-one-branch candidates", sorted(one))
    print("At 47 in union",sum(sum(p[2])==47 for p in P3))
    for k in ("deficient2","deficient3"):
        print(k,Counter(z for p,L,z in output[k]))
        for p,L,z in output[k]: print(p,L,z)
    Path("straight.json").write_text(json.dumps(output,separators=(",",":"))+"\n")

if __name__=="__main__":
    main()
