"""Weighted volume descent. All bounds are necessary only."""
from integrated import *
from tower import patterns,Counter,F
from math import lcm
from itertools import accumulate
from sys import argv
def finite(filename):
 return [(f,c,(e+9999)//10000,tuple(a)) for mask,c,f,e,*a in read(filename)]
explicit=finite('exact.txt')
eight=finite('best8.txt')
@lru_cache(None)
def possible(t,b,H):
 ans=set()
 if t<=caplim(b):
    for f,c,limit,u in explicit:
        if c<=b and limit<=t and u[0]<=H*f:ans.add((f,u))
 else:
    assert t<=30,(t,b,H)
    if t>=29:
        assert b<=(12 if t==30 else 15),(t,b,H)
        for f,c,limit,u in eight:
            if c<=b and limit<=t and u[0]<=H*f:ans.add((f,u))
    for low,f,v in [(8,2,(1,)*4),(17,3,(2,)+(1,)*5),(22,4,(2,)*3+(1,)*4),(30,4,(3,)+(1,)*7),(30,5,(3,2,2,2,1,1,1,1)),(27,3,(1,)*9)]:
        if low<=t:
            for g in range(1,min(b,H*f//v[0])+1):
                if gcd(f,g)==1:ans.add((f,tuple(g*x for x in v)))
 return sorted(ans)
def loss(t,d):
 if d==2:
    if t%2:return 100
    if t<=20:return 6
    if t<=28:return 3
 if d==3:
    if t<20:return 100
    if t==20:return 18
    if t<=23:return 8
    if t==24:return 6
    if t<=26:return 4
 return 0
# cost for at least n new labels among p occurrences off old grid
@lru_cache(None)
def charge(f,H,p,u):
    if len(u)>p or max(u)>H*f:return ()
    k=len(set(u));m=len(u)
    a=[s**3 for s in range(1,H*f+1) if s%f and s not in u][:p-m]
    return tuple((k+j,sum(x**3 for x in u)+v+p-m-j) for j,v in enumerate(accumulate([0]+a)))
@lru_cache(None)
def options(t,b,H):
    # nonintegral exactly t pieces. d => r => minimum volume in final units
    if not t:return {1:{0:0}}
    if t<16:return {}
    V=defaultdict(dict)
    # Take least mandatory volume over each witness family for given p and r
    choices=defaultdict(dict)
    for f,u in possible(t,b,H):
        for p in list(range(len(u),t-16+1))+[t]:
            for r,v in charge(f,H,p,u):
                Z=choices[f,p]
                if v<Z.get(r,10**30):Z[r]=v
    for (f,p),prices in choices.items():
        for d,vals in options(t-p,b*f,H*f).items():
            cap=t-loss(t,d*f)
            if cap<1:continue
            R=V[d*f]
            for r,v in prices.items():
                for j,y in vals.items():
                    k=min(cap,r+j)
                    z=v*d**3+y
                    z=((z+(d*f)**3-1)//(d*f)**3)*(d*f)**3
                    if z<R.get(k,10**30):R[k]=z
    return {x:z for x,z in V.items() if z}
def halfsets():
 A=[]
 for t,c in sorted(patterns(4),key=lambda a:sum(a[1].values())):
    c[F(1,2)]=6
    if not any(h<=c for h in A):A.append(c)
 return A
half=halfsets()
def basic(K):
 A=[]
 for q,*x in read("rectangle.txt"):
    r=Counter(F(t,2*q)for t in x)
    w=sum(F(q,t)for t in x)
    for v,*y in read("fullnet.txt"):
        if w+sum(F(v,t)for t in y)<=K-5:
            A.append(Counter({F(1,2):5})+r+Counter(F(t,2*v)for t in y))
 return A
def five(K):
 from itertools import combinations_with_replacement
 for a,b in combinations_with_replacement(basic(K),2):
    z=a&b
    slots=[k for k in sorted(z) if k!=F(1,2)for _ in range(z[k])]
    def gen(i,t,r):
        if t==0:
            yield a+b-r-Counter({F(1,2):5})
            return
        if i==len(slots) or t<0:return
        v=slots[i];j=i+1
        while j<len(slots) and slots[j]==v:j+=1
        for n in range(j-i+1):
            yield from gen(j,t-v*n, r+Counter({v:n}))
    yield from gen(0,F(3,2),Counter())
@lru_cache(None)
def branches(K):
 A=defaultdict(set)
 for q,b,*z in catalog:
    if q==2:continue
    if sum(z[1::2])>K:continue
    idx=seeds.index((q,tuple(z[::2])))+1
    h=Counter({F(x,q):n for x,n in zip(z[::2],z[1::2])})
    if h[F(1,2)]>4:continue
    A[idx].add(tuple(sorted(h.items(),reverse=True)))
 for h in half:
    if sum(h.values())<=K:A[19].add(tuple(sorted(h.items(),reverse=True)))
 for h in five(K):
    if sum(h.values())<=K:A[20].add(tuple(sorted(h.items(),reverse=True)))
 for idx,rows in A.items():
    C=[]
    for row in sorted(rows,key=lambda a:sum(n for s,n in a)):
        h=Counter(dict(row))
        if any(m<=h for m in C):continue
        C.append(h)
    A[idx]=C
 return A
@lru_cache(None)
def solve(K):
 out=defaultdict(dict)
 if K<12:return {}
 for Q,r in solve(K-7).items():
    out[0][2*Q]=r+1
 for idx,rows in branches(K).items():
    for h in rows:
        q=lcm(*(x.denominator for x in h))
        u={int(s*q):n for s,n in h.items()}
        H=q-max(u);b=q-min(u);t=K-sum(u.values())
        if idx>=19:b=q
        V=q**3-sum(k**3*n for k,n in u.items())
        if V<=0:continue
        # extra old integers
        a=[s**3 for s in range(1,H+1) if s not in u][:t]
        for N in [0]+list(range(16,t+1)):
            for d,R in options(N,b,H).items():
                Q=q*d
                for r,v in R.items():
                    if V*d**3<v+(t-N)*d**3:continue
                    for j in range(min(t-N,len(a)),-1,-1):
                        s=sum(a[:j])+t-N-j
                        if (V-s)*d**3>=v:
                            y=len(h)+r+j
                            out[idx][Q]=max(y,out[idx].get(Q,0));break
 final={}
 for x,row in out.items():
    for Q,r in row.items():
        final[Q]=max(r,final.get(Q,0))
        if r>=7:print(K,x,Q,r,file=report)
 print("summary",K,len(final),max(final,default=0),max(final.values(),default=0))
 prev=envelope(K)
 return {Q:min(r,prev[Q])for Q,r in final.items() if Q in prev}
if __name__=='__main__':
 report=open("report3.txt","w")
 A=solve(47);print(options.cache_info())
 old=dict(read("remaining-high.txt"));B={q:min(r,A.get(q,0))for q,r in old.items() if A.get(q,0)>=10}
 print("total",len(B),max(B),max(B.values()),sum(x-9 for x in B.values()))
 print(B)
 Path("tight3.txt").write_text("".join(f"{q} {r}\n"for q,r in B.items()))
