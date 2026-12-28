"""Compute the final primitive grid envelope after the first witness."""
from pathlib import Path
from functools import lru_cache
from math import isqrt
def lower(m):
    # m^2/T > h-1 forces a line of at least h squares
    h=isqrt(m-1)+1
    for T in range(8,38):
        if T*T<m**3:continue
        if (h-1)*T>=m*m:return T
        if T>=h*h and (T-h*h)**2*(h-1)>=h*(m-h)**3:return T
    return 38
def factors():
    table={}
    for row in open("dual.txt"):
        m,f,h=map(int,row.split())
        t=lower(m)
        if h*h>=m:
            while t<h*h or (t-h*h)**2*(h-1)<h*(m-h)**3:t+=1
        table[m,f]=min(table.get((m,f),38),t)
    profile={}
    for row in open("ceilings.txt"):
        m,f,h=map(int,row.split())
        v=lower(m)
        if h*h>=m:
            while v<h*h or (v-h*h)**2*(h-1)<h*(m-h)**3:v+=1
        profile[m,f]=min(profile.get((m,f),38),v)
    table={k:max(v,profile.get(k,38)) for k,v in table.items()}
    print("costs",sorted(table.items()))
    return table
def solve():
    F=factors()
    S=[{1} for _ in range(38)]
    for n in range(8,38):
        for (m,f),lo in F.items():
            if n>=lo:S[n].update(f*t for t in S[n-m])
        assert S[n-1]<=S[n]
    print("thresholds",[(m,lower(m)) for m in range(4,12)])
    print("maxima",[(n,len(S[n]),max(S[n]))for n in range(8,38)])
    L=[tuple(map(int,v.split()))for v in open("lifts.txt")]
    print("first steps",len(L))
    @lru_cache(None)
    def recur(t,cap):
        ans={1}
        if t<8:return ans
        if t<=12:return {1,2}
        # apply the lift table whenever its envelope covers the instance
        maxT=37 if cap<=3 else 35 if cap<=5 else 33 if cap==6 else 32 if cap<=10 else 0
        if t<=maxT:
            valid={(m,f) for c,m,f,low in L if c<=cap and max(F.get((m,f),38),low)<=t}
        else:
            valid={(m,f) for (m,f),lo in F.items() if t>=lo}
        for m,f in valid:
            if m==9 and t==27 and f!=3:continue
            ans.update(f*v for v in recur(t-m,cap*f))
        assert ans<=S[t]
        return ans
    minimum={}
    for line in open("rank.txt"):
        m,f,*r=map(int,line.split())
        minimum[m,f]=min(minimum.get((m,f),99),len(set(r)))
    @lru_cache(None)
    def budget(t,cap,j):
        ans={1}
        if t<8 or not j:return ans
        if t<=12:return {1,2}
        maxT=37 if cap<=3 else 35 if cap<=5 else 33 if cap==6 else 32 if cap<=10 else 0
        if t<=maxT:
            valid={(m,f) for c,m,f,low in L if c<=cap and max(F.get((m,f),38),low)<=t}
        else:
            valid={(m,f) for (m,f),lo in F.items() if t>=lo}
        for m,f in valid:
            if m==9 and t==27 and f!=3:continue
            if minimum[m,f]<=j:
                ans.update(f*v for v in budget(t-m,cap*f,j-minimum[m,f]))
        assert ans<=recur(t,cap)
        return ans
    seeds=sorted({(a,tuple(z[::2])) for a,b,*z in (map(int,v.split()) for v in open("tri.txt"))})
    sub={i:set() for i in range(3,19)}
    first=[tuple(map(int,v.split()))for v in open("choices.txt")]
    bounds={}
    U=set()
    refined={i:set()for i in range(3,19)}
    small={j:set() for j in range(9,16)}
    ans=set()
    cases={}
    for v in open("tri.txt"):
        q,b,*z=map(int,v.split())
        for K,r in [(47,1),(40,2)]:
            if q==2 and K==47:continue
            T=K-sum(z[1::2])
            cur={r*q*t for t in recur(T,q-min(z[::2]))}
            idx=seeds.index((q,tuple(z[::2])))+1
            capacity=q-min(z[::2])
            assert T<=(37 if capacity<=3 else 35 if capacity<=5 else 33 if capacity==6 else 32) and capacity<=10
            bias=int(K==40)
            bounds[idx]=max(bounds.get(idx,0),min(q-1, len(z)//2+T)+bias)
            U.add(r*q)
            if idx>2 and K==47:refined[idx].add(q)
            triples=set()
            oldvol=sum(y**3*n for y,n in zip(z[::2],z[1::2]))
            for hit,c,f,cost,*x in first:
                if q<=6 and not (hit>>(idx-1)&1):continue
                m=len(x)
                if c>capacity or cost>T*10000 or F.get((m,f),38)>T:continue
                if m==9 and T==27 and f!=3:continue
                if x[0]+z[0]*f>q*f:continue
                if oldvol*f**3+sum(w**3 for w in x)>(q*f)**3:continue
                if sum(w*w for w in x)>(q*q-b)*f*f:continue
                y=sorted(x+[u*f for u,n in zip(z[::2],z[1::2]) for _ in range(n)],reverse=True)
                if any(i+1>(q*f//w)**3 for i,w in enumerate(y)):continue
                # If the nonintegral step is the last one, qf limits the total labels.
                # Otherwise at least 8 further cubes are required.
                bnd=len(z)//2+len(set(x))+T-m
                if T-m<8:bnd=min(q*f-1,bnd)
                bounds[idx]=max(bounds[idx],bnd+bias)
                triples.add((m,f,len(set(x))))
            for m,f,d in triples:
                U.update(r*q*f*t for t in recur(T-m,capacity*f))
                if K==47 and idx>2 and d+len(z)//2<=9:
                    refined[idx].update(q*f*t for t in budget(T-m,capacity*f,9-len(z)//2-d))
            if T>=0:assert all(t//(r*q) in S[T] for t in cur)
            cases.setdefault((K,q),set()).update(cur)
            ans|=cur
            for j in small:
                if j==9 and (K==40 or len(z)==2):continue
                choices={r*q*t for t in budget(T,q-min(z[::2]),j-len(z)//2-int(K==40))}
                small[j].update(choices)
                if j==9:sub[1+seeds.index((q,tuple(z[::2])))].update(choices)
    print("unions",[(k,len(v),max(v)) for k,v in sorted(cases.items())])
    print("total",len(ans),max(ans),sum(t>=16 for t in ans),sum(16<=t<=1296 for t in ans))
    for j,v in small.items():
        print("size limit",j,len(v),max(v))
        Path(f"limit{j}.txt").write_text("".join(str(t)+"\n" for t in sorted(v)))
    for i,vals in sub.items():print("seed",i,seeds[i-1],len(vals),max(vals))
    union=set().union(*(sub[i] for i in [3,4,8,9,14,15,18]))
    print('remaining nine',len(union),max(union))
    Path("open9.txt").write_text("".join(str(t)+"\n" for t in sorted(union)))
    Path("open9-by-family.txt").write_text("".join(" ".join(map(str,[i]+sorted(sub[i])))+"\n"for i in [3,4,8,9,14,15,18]))
    assert U<=ans and all(refined[i]<=sub[i] for i in sub)
    print("labels",sorted(bounds.items()), max(bounds.values()))
    print("strong",len(U),max(U))
    for i,v in refined.items():print("refined",i,len(v),max(v))
    S=set().union(*(refined[i] for i in [3,4,8,9,14,15,18]))
    print("rest",len(S),max(S))
    Path("strong.txt").write_text("".join(str(t)+"\n" for t in sorted(U)))
    Path("remaining.txt").write_text("".join(" ".join(map(str,[i]+sorted(refined[i])))+"\n"for i in [3,4,8,9,14,15,18]))
    Path("envelope.txt").write_text("".join(str(t)+"\n" for t in sorted(ans)))
if __name__=="__main__":solve()
