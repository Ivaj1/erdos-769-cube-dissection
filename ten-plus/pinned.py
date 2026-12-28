"""Strengthen every root using the actual multiset union in a positioned triple."""
from refine import *
def starts(i):
    with open(f"rule{i}.txt")as f:
        q,k,*s=map(int,next(f).split())
        n=s.pop(); assert k==len(s)
        counts=set()
        for l in f:
            z=list(map(int,l.split()))
            assert len(z)==k*(2+q)
            counts.add(tuple(a+b for a,b in zip(z[:k],z[k:2*k])))
    return [Counter({x:v for x,v in zip(s,t)if v}) for t in sorted(counts)],q
def tighter(q):
    for i in (16,):
        C,d=starts(i)
        for c in C:
            if any(t<c for t in C):continue
            H=d-max(c);b=d-min(c)
            R=47-sum(c.values())
            V=d**3-sum(x**3*n for x,n in c.items())
            if q%d:continue
            ok=False
            for n in range(16,R+1):
                for r,v in options(n,b,H).get(q//d,{}).items():
                    if v<=(V-R+n)*(q//d)**3:ok=True
            if ok:yield i,c,d,H,b
if __name__=="__main__":
 for q in [120,80]:
    z=set()
    for i,c,d,H,b in tighter(q):
        m=min(dict(read("tight12.txt"))[q],top[47,i,q])
        a=Search(47,i,d,c,H,b,q,10)
        a.recur(a.init,{})
        print(q,i,lo(c),len(a.alive))
        for x,R,V,L,W in a.alive:z.add(row(47,q,i,m,x,L,W))
    print(q,len(z))
    with open(f"pins{q}.txt","w")as f:
        for s in sorted(z):print(s,file=f)
