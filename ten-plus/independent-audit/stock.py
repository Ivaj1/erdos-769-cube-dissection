"""Second reconstruction of multi-grid supports and the later shape file.
Uses the target-grid anchor reconstruction in envelope.py, not multi2.py."""
from envelope import *
from itertools import accumulate
ceilroot=[next(j for j in range(5) if j**3>=i) for i in range(48)]
def least(d):
    return max(v for u,v in ((1,16),(3,20),(4,22),(5,30),(6,24),(7,30),(8,26),(11,30),(12,27),(16,29),(24,30)) if d%u==0)
def divs(q):return [d for d in range(2,q+1) if q%d==0]
@cache
def shapes(Q,d,b):
    # Every side strictly below Q is eligible, including any initial side.
    result={}
    def save(v,c):
        t=tuple(sorted(Counter(v).items()))
        if t[-1][0]<Q:result[t]=min(result.get(t,c),c)
    if cap(b):
        for _,c,f,e,*v in lifts:
            if e<=cap(b)*10000 and c<=b and d%f==0:
                save((x*(d//f) for x in v),d*c)
    else:
        for L,f,v in simple:
            if L>28 or d%f:continue
            for m in range(1,b+1):
                if gcd(m,f)==1:save((m*x*(d//f) for x in v),m*d)
    return [(v,c,sum(F(n,s) for s,n in v)) for v,c in sorted(result.items())]
plans=[]
for Q in sorted(set(I)|{q//2 for q in I if q%2==0}):
    for d in divs(Q):
        a=shapes(Q,d,Q//d)
        plans.append((Q,d,max(28,cap(Q//d)),len(a)))
        for v,c,w in a:plans.append((c,w.numerator,w.denominator,len(v),*sum(v,())))
assert plans==table(ref/'plans.txt')
print('checked plans',len(plans),flush=True)
def encoded(v):return (len(v),*sum(sorted(v.items(),reverse=True),()))
found=set()
def check(K,Q,i,hi,goal,q,z):
    H=(q-max(z))*(Q//q)
    A=Counter(x*(Q//q) for x in z)
    div=divs(Q)
    # If q does not divide Q/d we cannot subtract an initial side.
    width={d:Q//d-((Q//d//q)*min(z) if i<19 and (Q//d)%q==0 else 0) for d in div}
    leasts={d:least(d) for d in div}
    todo=[(A,{})]
    while todo:
        u,previous=todo.pop()
        count=K-u.total()
        available=Q**3-sum(x**3*n for x,n in u.items())
        if count<0 or available<count or available>count*H**3 or len(u)+count<goal:continue
        items=sorted(u.elements(),reverse=True)
        if any(x*ceilroot[j]>Q for j,x in enumerate(items,1)):continue
        live={d:[x for x in items if x%d] for d in div}
        T={d:len(live[d])+count for d in div}
        credits={d:T[d]-leasts[d] for d in div}
        if min(credits.values())<0:continue
        alphabet=[s for s in range(1,H+1) if all(credits[d] or s%d for d in div)]
        fresh=[s for s in alphabet if s not in u]
        m=max(0,goal-len(u))
        if len(fresh)<m or (count and not alphabet):continue
        if count and not (sum(x**3 for x in fresh[:m])+(count-m)*alphabet[0]**3<=available
                         <=sum(x**3 for x in list(reversed(fresh))[:m])+(count-m)*alphabet[-1]**3):continue
        costs={}
        candidates=[]
        for d in div:
            if T[d]>max(28,cap(width[d])):continue
            p0=max([d]+[max(ceilroot[j]*x,(x//d+1)*d) for j,x in enumerate(live[d],1)])
            if d in previous:
                if p0*previous[d]>T[d]:break
                costs[d]=previous[d]
                continue
            more={}
            for shape,c,w in shapes(Q,d,width[d]):
                if max(c,p0)*w>T[d]:continue
                inc=[x for x,n in shape for _ in range(n-u[x])]
                if len(inc)>count or sum(s**3-1 for s in inc)>available-count:continue
                if any(sum(n*x*x*(x+e-x%e) for x,n in shape if x%e)>available+sum(x**3 for x in live[e]) for e in div):continue
                t=tuple(sorted(inc))
                more[t]=min(more.get(t,w),w)
            if not more:break
            if () in more:more={x:w for x,w in more.items() if not x or w<more[()]}
            costs[d]=min(more.values())
            candidates.append((() in more,len(more),d,more))
        else:
            limits={d:T[d]//w for d,w in costs.items()}
            edge={}
            for d,p in limits.items():
                maxs=live[d][0] if live[d] else 0
                if p<d or p**3<sum(x**3 for x in live[d]):break
                edge[d]=min(H,p-maxs,p-p%d-1)
                if available>credits[d]*(H-H%d)**3+min(count*edge[d]**3,p**3-sum(x**3 for x in live[d])):break
            else:
                free=[x for x in alphabet if all(x%d==0 or x<=edge[d] for d in limits)]
                if (count and not free) or len(set(free)-set(u))<m:continue
                sizes=[free[-1]]*count if count else []
                for d,p in limits.items():
                    for j in range(credits[d],count):
                        sizes[j]=min(sizes[j],edge[d],p//ceilroot[j+1-credits[d]])
                if sum(x**3 for x in sizes)<available:continue
                if candidates:
                    _,_,e,more=min(candidates)
                    for inc,w in more.items():
                        todo.append((u+Counter(inc),{**previous,e:w}))
                else:
                    found.add((K,Q,i,hi,*encoded(u),len(limits),*sum(sorted(limits.items()),()),len(free),*free))
for K in [40,47]:
    pool=list(roots(K,True))
    for Q0,r in I.items():
        if K==40 and top.get((47,0,Q0),0)<10:continue
        Q=Q0 if K==47 else Q0//2
        for i,q,z,V in pool:
            r0=top.get((K,i,Q),0)
            goal=9 if K==40 else 10
            if Q%q==0 and r0>=goal:check(K,Q,i,min(r0,r),goal,q,z)
    print('through K',K,'rows',len(found),flush=True)
expected=table(ref/'supports.txt')
assert len(set(expected))==len(expected)==13511
a=found-set(expected);b=set(expected)-found
assert not a and not b,(len(a),len(b),next(iter(a),None),next(iter(b),None))
print('all corrected supports agree')
