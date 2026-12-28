"""Bounds for primitive grids of 47-piece dissections using geometric
reduction and the first active plane. Integer arithmetic only."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from math import gcd
def read(path):
    return [tuple(map(int,row.split())) for row in open(path)]
catalog=read("tri.txt")
seeds=sorted({(q,tuple(z[::2]))for q,b,*z in catalog})
maskset={(m,f)for m,f,*z in read("ord.txt")}
cost={(m,f):t for m,f,t in read("thresholds.txt") if m>=9 or f==2 or (m,f) in maskset}
base=read("exact.txt")
first=defaultdict(list)
for mask,c,f,e,*u in base:
    m=len(u)
    if (m,f) in cost:
        t=max((e+9999)//10000,cost[m,f])
        first[c].append((t,m,f,len(set(u)),tuple(u),mask))
small8=read('best8.txt')
def caplim(c):
    return 37 if c<=3 else 35 if c<=5 else 33 if c==6 else 32 if c<=10 else 0
@lru_cache(None)
def allowed(t,b):
    best={}
    if t<=caplim(b):
        for c in range(1,b+1):
            for l,m,f,d,u,mask in first[c]:
                if l<=t:
                    best[m,f]=max(best.get((m,f),0),d)
    else:
        for (m,f),low in cost.items():
            if t==30:assert b<=12
            if m==8 and f==2:
                if t<29:continue
                assert (t==29 and b<=15)or(t==30 and b<=12)
                for mask,c,g,e,*x in small8:
                    if c<=b and e<=t*10000:
                        best[m,f]=max(best.get((m,f),0),len(set(x)))
                continue
            if m==9 and f>3:continue
            if low<=t:
                tab={(4,2):(8,1),(6,3):(17,2),(7,4):(22,2),(8,4):(30,2),(8,5):(30,3),(9,3):(27,1)}
                minimum,w=tab[m,f]
                if t<minimum:continue
                best[m,f]=w
    return [(m,f,d)for (m,f),d in best.items() if not(m==9 and t==27 and f!=3)]
@lru_cache(None)
def fresh(t,b,H):
    # Grid has at most H positive integral labels still compatible with
    # the largest initial tile. Only nonintegral pieces count toward t.
    # Return factor => upper bound on their number of distinct labels.
    out={1:0}
    if t<16:return out
    if t>30:assert t<=caplim(b)
    for m,f,d in allowed(t,b):
        room=H*(f-1)
        for used in range(m,t+1):
            seen=min(room,d+used-m)
            for e,j in fresh(t-used,b*f,H*f).items():
                if e*f==3:
                    if t<20:continue
                    if t==20:seen=min(seen,2)
                out[e*f]=max(out.get(e*f,0),seen+j)
    return out
def first_ok(q,s,n,b,idx,T):
    A=q-s[-1]
    assert T<=caplim(A)
    v=sum(w**3*h for w,h in zip(s,n))
    for c in range(1,A+1):
        for low,m,f,d,x,mask in first[c]:
            if low>T or (q<=6 and not(mask>>(idx-1)&1)):continue
            if m==9 and T==27 and f!=3:continue
            if x[0]+f*s[0]>q*f:continue
            if v*f**3+sum(t**3 for t in x)>(q*f)**3:continue
            if sum(t*t for t in x)>(q*q-b)*f*f:continue
            y=sorted(list(x)+[w*f for w,h in zip(s,n) for _ in range(h)],reverse=True)
            if any(j+1>(q*f//t)**3 for j,t in enumerate(y)):continue
            yield m,f,d
@lru_cache(None)
def envelope(K):
    if K<8:return {}
    # K=12 has only half sections and the deletion is impossible.
    if K==12:return {}
    assert K in (19,26,33,40,47)
    result={}
    def save(Q,r):
        result[Q]=max(result.get(Q,0),min(r,Q-1))
    for u,r in envelope(K-7).items():save(2*u,r+1)
    branches={}
    for q,b,*z in catalog:
        if q==2:continue
        s=tuple(z[::2]);n=z[1::2];T=K-sum(n)
        if T<0:continue
        idx=seeds.index((q,s))+1
        H=q-s[0]
        old=H-sum(x<=H for x in s)
        j=len(s)
        save(q,j+min(T,old))
        if T<16:continue
        for m,f,d in set(first_ok(q,s,n,b,idx,T)):
            for used in range(m,T+1):
                seen=min(d+used-m,old+H*(f-1))
                for e,r in fresh(T-used,(q-s[-1])*f,H*f).items():
                    if e*f==3 and T<20:continue
                    Q=q*f*e
                    V=Q**3-sum(h*(w*f*e)**3 for w,h in zip(s,n))
                    room=0;reserved={w*f*e for w in s}
                    for y in range(1,H*f*e+1):
                        if y in reserved:continue
                        if y**3>V:break
                        V-=y**3;room+=1
                    save(Q,j+min(room,seen+r))
                    key=idx
                    u,v=branches.get(key,(0,0))
                    branches[key]=(max(u,q*f*e),max(v,j+min(room,seen+r)))
    print("core",K,len(result),max(result,default=0),max(result.values(),default=0))
    print("families",sorted(branches.items()))
    return result
if __name__=="__main__":
    out=envelope(47)
    old={q for q, in read("strong.txt")}
    print("new outside old",sorted(set(out)-old))
    keep=sorted(set(out)&old)
    print("all",len(keep),max(keep),max(out[q]for q in keep))
    high=[q for q in keep if out[q]>=10]
    print("10 or more",len(high),max(high))
    for v in (9,10,12,15,18,20,23,25,27,29,31,33,35):
        a=[q for q in keep if out[q]>=v]
        print(v,len(a),max(a,default=0))
    Path("integrated.txt").write_text("".join(f"{q} {out[q]}\n" for q in keep))
