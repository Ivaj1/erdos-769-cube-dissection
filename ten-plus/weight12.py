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
 if any(d%v==0 and t<k for v,k in [(3,20),(4,22),(6,24),(8,26),(12,27),(16,29),(24,30)]):return 100
 if d==2:
    if t%2:return 100
    if t<=20:return 6
    if t==22:return 5
    if t<=28:return 3
 if d==4 and t<=25:return 8
 if d==3:
    if t<20:return 100
    if t==20:return 18
    if t<=23:return 8
    if t==24:return 6
    if t<=26:return 4
 if t<30 and any(d%p==0 for p in (5,7,11)):return 100
 return 0
# cost for at least n new labels among p occurrences off old grid
@lru_cache(None)
def charge(f,H,p,u):
    if len(u)>p or max(u)>H*f:return ()
    k=len(set(u));m=len(u)
    a=[s**3 for s in range(1,H*f+1) if s%f and s not in u][:p-m]
    return tuple((k+j,sum(x**3 for x in u)+v+p-m-j) for j,v in enumerate(accumulate([0]+a)))
@lru_cache(None)
def lossfloor(t,d):
    if d==1:return 0
    L=100
    if t<16:return L
    if t<30 and any(d%p==0 for p in (5,7,11)):return L
    if d==2:return loss(t,d)
    if d==3:return loss(t,d)
    # try every f for N<=37, retaining a relaxed zero-loss transition above 30 if needed
    if t>=30:return loss(t,d)
    for f,m,c,minimum in [(2,4,3,8),(2,8,0,29),(3,6,4,17),(3,9,0,27),(4,7,5,22),(4,8,6,30),(5,8,5,30)]:
        if t<minimum or d%f:continue
        if f==d:L=min(L,c)
        for j in range(16,t-m+1):
            if f!=d:L=min(L,c+lossfloor(j,d//f))
    return max(L,loss(t,d))
@lru_cache(None)
def pathloss(u,f,d,t,p,H):
    # p become integral on extension f. d is the full factor.
    lo=loss(t,d)
    for w in [2,3,4,5,6,8,9,10,12]:
        if w>=d or d%w:continue
        # if w divides d/f then every newly integral member is outside
        fixed=[a for a in u if a*(d//f)%w==0]
        n0=len(fixed); dup=n0-len(set(fixed))
        nlo=p if not(d//f%w) else n0
        nhi=t-sum(a*(d//f)%w!=0 for a in u)
        floor=100
        for j in range(max(16,t-nhi),t-nlo+1):
            floor=min(floor,lossfloor(j,w)+max(dup,t-j-H*(d//w-1)))
        lo=max(lo,floor)
    return lo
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
                Z=choices[f,p,u]
                if v<Z.get(r,10**30):Z[r]=v
    for (f,p,u),prices in choices.items():
        for d,vals in options(t-p,b*f,H*f).items():
            cap=t-pathloss(u,f,d*f,t,p,H)
            if cap<1:continue
            R=V[d*f]
            for r,v in prices.items():
                for j,y in vals.items():
                    k=min(cap,r+j)
                    z=v*d**3+y
                    z=((z+(d*f)**3-1)//(d*f)**3)*(d*f)**3
                    if z<R.get(k,10**30):R[k]=z
    return {x:z for x,z in V.items() if z and not (
        (x==16 and t==29 and b<=10) or (x==12 and t==27 and b<=10)
        or (x==24 and t==31 and b<=5)
        or (x==20 and t<=31 and b<=10)
        or (x==40 and t==34 and b<=3))}
def halfsets():
 A=[]
 for t,c in sorted(patterns(4),key=lambda a:sum(a[1].values())):
    c[F(1,2)]=6
    if not any(h<=c for h in A):A.append(c)
 return A
half=halfsets()
@lru_cache(None)
def anticatalog(k):
 if k==1:
    allC={tuple(sorted(F(x,q)for x in z if 2*x!=q))for q,*z in read("single.txt")}
    return [Counter(t) for t in sorted(allC)]
 return [Counter(F(t,2*q) for t in z) for q,*z in read("rectangle.txt" if k==2 else "fullnet.txt")]
def basic(K,h):
    for k in range((h+1)//2,min(3,h-1)+1):
        for a in anticatalog(k):
            for b in anticatalog(h-k):
                c=a+b
                if sum(F(v,2*s)for s,v in c.items())<=K-h:yield c+Counter({F(1,2):h})
def paired(K,h):
 from itertools import combinations_with_replacement
 for a,b in combinations_with_replacement(basic(K,h),2):
    z=a&b
    slots=[k for k in sorted(z)if k!=F(1,2)]
    def gen(i,t,r):
        if t==0:
            yield a+b-r-Counter({F(1,2):h})
            return
        if i==len(slots) or t<0:return
        v=slots[i]
        for n in range(z[v]+1):
            yield from gen(i+1,t-v*n,r+Counter({v:n}))
    yield from gen(0,F(8-h,2),Counter())
@lru_cache(None)
def branches(K):
 A=defaultdict(set)
 for q,b,*z in catalog:
    if q==2:continue
    if sum(z[1::2])>K:continue
    idx=seeds.index((q,tuple(z[::2])))+1
    h=Counter({F(x,q):n for x,n in zip(z[::2],z[1::2])})
    if h[F(1,2)]>1:continue
    A[idx].add(tuple(sorted(h.items(),reverse=True)))
 for h in half:
    if sum(h.values())<=K:A[19].add(tuple(sorted(h.items(),reverse=True)))
 for g in (3,4,5):
    for h in paired(K,g):
        if sum(h.values())<=K:A[25-g].add(tuple(sorted(h.items(),reverse=True)))
 for idx,rows in A.items():
    C=[]
    for row in sorted(rows,key=lambda a:sum(n for s,n in a)):
        h=Counter(dict(row))
        if any(m<=h for m in C):continue
        C.append(h)
    A[idx]=C
 return A
@lru_cache(None)
def alternate(K,Q,U):
    cap=K
    u=dict(U)
    T=K-sum(u.values())
    h=Q-max(u)
    for d in range(2,Q+1):
        if Q%d:continue
        n=sum(v for x,v in u.items()if x%d)
        j=sum(1 for x in u if x%d)
        free=h//d-sum(1 for x in u if x<=h and x%d==0)
        hi=0
        for a in range(max(16,n),T+n+1):
            val=min(a-lossfloor(a,d),a-n+j)
            if val<j:continue
            hi=max(hi,val+len(u)-j+min(free,T+n-a))
        cap=min(cap,hi)
        if cap<=0:break
    return cap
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
                cap=alternate(K,Q,tuple((x*d,v)for x,v in u.items()))
                if cap<=0:continue
                for r,v in R.items():
                    if V*d**3<v+(t-N)*d**3:continue
                    for j in range(min(t-N,len(a)),-1,-1):
                        s=sum(a[:j])+t-N-j
                        if (V-s)*d**3>=v:
                            y=min(cap,len(h)+r+j)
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
 report=open("report12.txt","w")
 A=solve(47);print(options.cache_info())
 old=dict(read("tight3.txt"));B={q:min(r,A.get(q,0))for q,r in old.items() if A.get(q,0)>=10}
 print("total",len(B),max(B),max(B.values()),sum(x-9 for x in B.values()))
 print(B)
 Path("tight12.txt").write_text("".join(f"{q} {r}\n"for q,r in B.items()))
