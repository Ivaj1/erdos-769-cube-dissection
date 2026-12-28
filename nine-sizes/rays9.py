"""Positive duration cones of pairs of endpoint orders. No floating point."""
from math import gcd,lcm,comb,isqrt
from itertools import combinations
from collections import Counter,defaultdict
from functools import lru_cache
def kernel(A,n):
    a=[list(r) for r in A]
    j=0;pv=[]
    for i in range(n):
        k=next((h for h in range(j,len(a))if a[h][i]),None)
        if k==None:continue
        a[k],a[j]=a[j],a[k]
        if a[j][i]<0:a[j]=[-x for x in a[j]]
        x=a[j][i]
        for h,row in enumerate(a):
            y=row[i]
            if h==j or not y:continue
            s=[z*x-y*t for z,t in zip(row,a[j])]
            g=gcd(*s)or 1
            a[h]=[z//g for z in s]
        pv.append(i);j+=1
    free=[i for i in range(n)if i not in pv]
    l=lcm(*(a[k][p]for k,p in enumerate(pv)))
    out=[[l*(i==j) for j in free]for i in range(n)]
    for k,p in enumerate(pv):out[p]=[-a[k][j]*(l//a[k][p])for j in free]
    return out
def read():
    for line in open('pairs9.txt'):
        a,*z=map(int,line.split());b=z[a];m,f=z[-2:]
        assert len(z)==a+1+b+2
        x,y=[tuple(sorted(set(w)-{0}))for w in (z[:a],z[a+1:-2])]
        yield m,f,*sorted((x,y))
def dot(v,u):return sum(x*y for x,y in zip(v,u))
def rays(m,X,Y):
    n=len(X)+len(Y)
    A=[[(x>>i)&1 for x in X]for i in range(m)]
    U=kernel([k+[-((y>>i)&1) for y in Y]for i,k in enumerate(A)],n)
    d=len(U[0])
    out=set()
    if not d:return ()
    for v in combinations(set(tuple(t)for t in U),d-1):
        R=kernel(v,d)
        if len(R[0])!=1:continue
        b=[x[0]for x in R]
        t=[dot(a,b)for a in U]
        if min(t)<0:
            if max(t)>0:continue
            t=[-x for x in t]
        g=gcd(*t)
        t=[x//g for x in t]
        x,y=t[:len(X)],t[len(X):]
        out.add(tuple(dot(h,x)for h in A)+(sum(x),sum(y)))
    return tuple(sorted(out))
def canon(R):
    from itertools import permutations
    if not R:return ()
    if len(R)>5:return R
    return min(tuple(sorted(zip(*(v[:-2]for v in r))))+tuple(v[-2:]for v in r)for r in permutations(R))
if __name__=='__main__':
    s=sorted(set(read()))
    print(len(s))
    c=Counter()
    for m,f,X,Y in s:
        r=rays(m,X,Y)
        c[m,f,canon(r)]+=1
    print(len(c))
    for k,n in c.most_common(45):print(k,n)
