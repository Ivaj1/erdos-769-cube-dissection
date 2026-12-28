#!/usr/bin/env python3
"""Stand-alone proof for exactly 47 and three sizes. No file inputs.
One/two sizes are dealt with in the manuscript. Works with Python 3.9+.
Uses the two-equation enumeration and a vertex-cover bound.
"""
from itertools import product
from math import gcd


def equations():
    for p,(mx,my,mz) in enumerate([(3,8,45),(8,3,45),(45,3,8)]):
        for r in range(2,mx+1):
            for i,j,k in product(range(4),range(4),range(1,r+1)):
                if not 1 <= i+j <= 3 or (r>3 and i+j+r-k>3):
                    continue
                for u,v,h in product(range(my+1),range(mz+1),range(1,r+1)):
                    d,e,f=i*v-j*u,k*v-j*h,i*h-k*u
                    if d*f<=0 or (e-f)*d<=0:
                        continue
                    g=gcd(d,e,f)
                    x,y,z=abs(d)//g,abs(e)//g,abs(f)//g
                    q=x*r
                    a,b,c=[(x,y,z),(y,x,z),(y,z,x)][p]
                    if not (a>b>c and a+b<=q<4*a and q<9*b):
                        continue
                    if any(q%s==0 for s in (a,b,c)[:p]):
                        continue
                    yield q,a,b,c


def candidates():
    for q,a,b,c in sorted(set(equations())):
        if (q//c)**3<47:
            continue
        for l in range(1,(q//a)**3+1):
            m,rem=divmod(q**3-47*c**3-l*(a**3-c**3),b**3-c**3)
            n=47-l-m
            if rem or min(m,n)<=0 or l+m>(q//b)**3:
                continue
            if (q%a and q%b and n*c<q) or l*a*a+m*b*b+n*c*c<2*q*q:
                continue
            yield q,(a,b,c),(l,m,n)


def residue(q,s,N):
    for i,r in enumerate(s):
        j,k=[z for z in range(3) if z!=i]
        def incidence(h):
            return range((s[h]//r)*N[h],((s[h]+r-1)//r)*N[h]+1)
        for m in sorted({q//r,(q+r-1)//r}):
            if not any(m*q*q==r*r*N[i]+s[j]**2*x+s[k]**2*y
                       for x,y in product(incidence(j),incidence(k))):
                return False
    return True


def bound(q,n,prior):
    # Each cover meets both-layer intervals at least once.
    covers=[tuple(t for t,b in enumerate(bits) if b)
            for bits in product((0,1),repeat=q)
            if all(u or v for u,v in zip(bits,bits[1:]))]
    def walk(x,left):
        if len(x)==q:
            if left==0:
                depths=[sum(x[t:t+3]) for t in range(q)]
                yield min(sum(prior[depths[t]] for t in I) for I in covers)
            return
        for h in range(min(left,len(prior)-1-sum(x[-2:]))+1):
            yield from walk(x+[h],left-h)
    a=list(walk([0,0],n))
    return max(a),len(a)


def main():
    rows=list(candidates())
    print("Two-equation profiles for k = 47")
    for p in rows:
        print(*p)
    survivors=[p for p in rows if residue(*p)]
    if len(rows)!=9 or len(survivors)!=4:
        raise ValueError("unexpected list")
    for q,s,N in survivors:
        if q==15 and s==(5,3,1):
            if not all(2*j<=k for i,j,k in product(*(range(n+1) for n in N))
                       if 25*i+9*j+k==225) or 2*N[1]*3<=N[2]:
                raise ValueError("Q=15 cut failed")
            print(q,"area cut",2*N[1]*3,">",N[2])
        elif s==(3,2,1):
            line=[(q-3*j)//2 for j in range(q//3+1)]
            plane=[bound(q,i,line)[0] for i in range((q//3)**2+1)]
            limit,number=bound(q,N[0],plane)
            if not limit<N[1]:
                raise ValueError("capacity failed")
            print(q,plane,number,limit,"<",N[1])
        else:
            raise ValueError("unhandled profile")
    print("No three-size candidate for 47 remains.")


if __name__=="__main__":
    main()
