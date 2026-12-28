"""Multi-grid support tests for individual anchors. No palette completion."""
import weight12 as w
from weight12 import *
from math import isqrt
def minimum(d):
 return max([16]+[z for e,z in [(3,20),(4,22),(6,24),(8,26),(12,27),(16,29),(24,30),(5,30),(7,30),(11,30)] if not d%e])
@lru_cache(None)
def need(d,b,H):
 m=minimum(d)
 for n in range(m,38):
    if n>caplim(b)and(n>30 or(n==30 and b>12)or(n==29 and b>15)):return n
    if d in options(n,b,H):return n
 return 38
def roots(K):
 for i,rows in branches(K).items():
    for h in rows:
        q=lcm(*(x.denominator for x in h))
        u={int(s*q):n for s,n in h.items()}
        H=q-max(u);b=q-min(u);t=K-sum(u.values())
        if i>=19:b=q
        V=q**3-sum(k**3*n for k,n in u.items())
        if V<=0:continue
        yield i,q,u,H,b,t,V
@lru_cache(None)
def forms(d,q,h,lim):
    out=[]
    if lim<=caplim(q):
        for f,c,e,u in explicit:
            if d%f or c>q or e>lim:continue
            if u[0]*(d//f)>h: continue
            out.append((tuple(x*d//f for x in u),c*d))
    else:
        assert lim==28
        for f,low,u in [(2,8,(1,)*4),(3,17,(2,)+(1,)*5),(4,22,(2,)*3+(1,)*4),(3,27,(1,)*9)]:
            if d%f:continue
            for g in range(1,min(q,h*f//(d*u[0]))+1):
                if gcd(f,g)==1:
                    out.append((tuple(x*g*d//f for x in u),g*d))
    return [(Counter(z),c,sum(F(1,t)for t in z))for z,c in out]
def lo(bound):
 return tuple(sorted(bound.items(),reverse=True))
def pack(Q,U):
 a=0
 for x,n in sorted(U.items(),reverse=True):
    a+=n
    if a>(Q//x)**3:return False
 return True
class Search:
 def __init__(self,K,i,q,u,H,b,Q,goal):
    self.Q=Q;self.K=K;self.limit=Q//q*H
    self.init=Counter({x*(Q//q):v for x,v in u.items()})
    self.ds=[d for d in range(2,Q+1)if Q%d==0]
    self.b={d:(b*(Q//q//d)if Q//d%q==0 else Q//d) for d in self.ds}
    self.low={d:minimum(d)for d in self.ds}
    self.seen=set()
    self.goal=goal
    self.alive=[]
 def recur(self,U,chosen):
    Q=self.Q;R=self.K-sum(U.values());h=self.limit
    r=len(U)
    if r+R<self.goal or R<0 or not pack(Q,U):return
    self.seen.add(lo(U))
    V=Q**3-sum(k**3*z for k,z in U.items())
    if V<R or R*h**3<V:return
    T={d:R+sum(v for x,v in U.items()if x%d)for d in self.ds}
    if any(T[d]<self.low[d]for d in self.ds):return
    # a proposed extra cube cannot overdraw a compulsory active count
    allowed=[x for x in range(1,h+1)if all(x%d or T[d]>self.low[d]for d in self.ds)]
    if R and (not allowed or V>allowed[-1]**3*R):return
    fresh=[x for x in allowed if not U[x]]
    if r+min(R,len(fresh))<self.goal:return
    # lower and upper volume for a given number of new sizes
    if R:
        RR=min(R,len(fresh))
        while RR:
            if sum(x**3 for x in fresh[:RR])+(R-RR)*allowed[0]**3<=V<=sum(x**3 for x in fresh[-RR:])+(R-RR)*allowed[-1]**3:break
            RR-=1
        if RR+r<self.goal:return
    best=None
    P={};room={}
    for d in self.ds:
        X=[x for x in U if x%d]
        P[d]=max([d]+[((x+d-1)//d)*d for x in X])
        room[d]=Q**3-sum(x**3*v for x,v in U.items()if x%d==0)
        seen=0
        for x in sorted(X,reverse=True):
            seen+=U[x];k=1
            while k**3<seen:k+=1
            P[d]=max(P[d],k*x)
    candidates={}
    need=[]
    for d in self.ds:
        t=T[d];b=self.b[d];L=max(28,caplim(b))
        if t>L:continue
        add={}
        if d in chosen:
            if chosen[d]*P[d]>t:return
            continue
        for A,c,W in forms(d,b,Q-1,L):
            if W*max(c,P[d])>t:continue
            if not A<=U:
                if sum((A-U).values())>R:continue
                if sum((x**3-1)*n for x,n in (A-U).items())>V-R:continue
            # Active volume on lines through the known squares
            if any(sum(x*x*((x+e-1)//e)*e*n for x,n in A.items()if x%e)>room[e] for e in self.ds):continue
            key=lo(U|A);add[key]=min(W,add.get(key,W))
        if not add:return
        if lo(U) in add:
            val=add[lo(U)]
            add={z:x for z,x in add.items() if x<val or z==lo(U)}
        candidates[d]=add
        if lo(U) not in add:need.append(d)
    limits={d:int(T[d]/z) for d,z in chosen.items()}
    limits.update({d:int(T[d]/min(r.values())) for d,r in candidates.items()})
    limit={}
    for d,p in limits.items():
        a=sum(n*x**3 for x,n in U.items()if x%d)
        if p**3<a:return
        M=max((x for x in U if x%d),default=0)
        lim=min(h,int(p//d)*d-1,p-M)
        limit[d]=lim
        old=min(V,(T[d]-self.low[d])*((h//d)*d)**3)
        if V>old+min(p**3-a,R*lim**3):return
    W=[x for x in allowed if all(x<=z or x%d==0 for d,z in limit.items())]
    if R and (not W or R*W[-1]**3<V):return
    fresh=[x for x in W if not U[x]]
    if r+min(R,len(fresh))<self.goal:return
    # For the rank k new occurrence, at most T[d]-M[d] are outside the diameter restriction.
    mx=0
    for k in range(1,R+1):
        X=W[-1]
        for d,lim in limit.items():
            t=k-T[d]+self.low[d]
            if t<=0:continue
            c=1
            while c**3<t:c+=1
            X=min(X,lim,limits[d]//c)
        mx+=X**3
    if mx<V:return
    if candidates:
        d=min(need or list(candidates),key=lambda v:len(candidates[v]))
        for z,t in sorted(candidates[d].items()):self.recur(Counter(dict(z)),{**chosen,d:t})
        return
    self.alive.append((U,R,V,limits,W))
 def run(self):
    self.recur(self.init,{})
    return self.alive
def calculate(K,Q,minimum_r):
    data=defaultdict(lambda:[0,0,0,0])
    for i,q,u,H,b,t,V in roots(K):
        if Q%q or top.get((K,i,Q),0)<minimum_r:continue
        A=Search(K,i,q,u,H,b,Q,minimum_r)
        z=A.run()
        D=data[i];D[0]+=1;D[1]+=len(A.seen);D[2]+=len(z);D[3]=max([D[3]]+[len(v)+r for v,r,*_ in z])
    print(K,Q,*sorted(data.items()),flush=True)
top={(k,i,q):r for k,i,q,r in read("report12.txt")}
if __name__=="__main__":
 for Q in map(int,argv[1:]):calculate(47,Q,10)
