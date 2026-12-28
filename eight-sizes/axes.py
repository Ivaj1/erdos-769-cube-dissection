from collections import Counter,defaultdict
from fractions import Fraction as F
from math import gcd,lcm
from itertools import product
from pathlib import Path
from functools import lru_cache
def squares(q,sides):
    xs=[0]*q
    n=Counter(sides)
    tiles=[]
    def gen():
        y=min(xs)
        if y==q:
            yield tuple(tiles)
            return
        x=xs.index(y)
        for s in n:
            if not n[s] or x+s>q or y+s>q or max(xs[x:x+s])!=y:continue
            xs[x:x+s]=[y+s]*s
            n[s]-=1
            tiles.append((x,y,s))
            yield from gen()
            tiles.pop()
            n[s]+=1
            xs[x:x+s]=[y]*s
    yield from gen()
def marked(T,x,y):
    s,= [s for u,v,s in T if u<=x<u+s and v<=y<v+s]
    h=tuple(sorted((u,t) for u,v,t in T if v<=y<v+t))
    v=tuple(sorted((v,t) for u,v,t in T if u<=x<u+t))
    return s,h,v
def sweep(T,q,axis,ls):
    return tuple(tuple(sum(1 for x,y,s in T if s==u and (x,y)[axis]<=k<(x,y)[axis]+s) for u in ls) for k in range(q))
def key(row):
    q,a,*p=map(int,row.split())
    return q,tuple(p[::2])
seeds=sorted(set(map(key,open("tri.txt"))))
def compact(q,ls):
    g=gcd(q,*ls)
    return (q//g,tuple(sorted(set(t//g for t in ls),reverse=True)))
def main():
    nets=[]
    for line in open("prior/reference/fullnet.txt"):
        q,*s=map(int,line.split()); nets.append((q,s))
    memo={}
    for idx,(q,ls) in enumerate(seeds,1):
        if idx<3:continue
        A=defaultdict(list);C=defaultdict(list)
        total=0
        for v,sides in nets:
            if q%v or not set(s*q//v for s in sides)<=set(ls):continue
            if v==2 and q!=4 and q%2:continue
            side=tuple(s*q//v for s in sides)
            if (q,side) not in memo:memo[q,side]=list(squares(q,side))
            for T in memo[q,side]:
                total+=1
                cnt=Counter(side)
                sw=[sweep(T,q,ax,ls) for ax in [0,1]]
                for x,y in product(range((q+1)//2),repeat=2):
                    s,h,vline=marked(T,x,y)
                    A[y,s,vline].append((x,h,cnt,sw))
                    C[x,y,s,h,vline].append((cnt,sw))
        pairs=set()
        groups=set()
        ntrip=0
        for (z,s,hz),pairsAB in A.items():
            # A=(Y,Z) and B=(X,Z)

            shared=Counter(t for u,t in hz)
            for y,hy,ca,sa in pairsAB:
                for x,hx,cb,sb in pairsAB:
                    for cc,sc in C.get((x,y,s,hx,hy),[]):
                        if tuple(sorted(ca|cb|cc,reverse=True))!=ls:continue
                        fixed=ca+cb-shared
                        centre=cc+Counter([s])-Counter(t for u,t in hy)-Counter(t for u,t in hx)
                        full=fixed+centre
                        if sum(t**3*n for t,n in full.items())>=q**3:continue
                        if any(sum(v for t,v in full.items()if t>=u)>(q//u)**3 for u in ls):continue
                        if sum(sorted(full.elements(),reverse=True)[:2])>q:continue
                        if len(centre) and min(centre.values())<=0:continue
                        ntrip+=1
                        def r(ca,cb,cc,sa,sb,z,hz):
                            shared=Counter(t for u,t in hz)
                            fixed=ca+cb-shared
                            centre=full-fixed
                            pinned=[]
                            for i in range(q):
                                u,= [t for a,t in hz if a<=i<a+t]
                                pinned+= [v+w-int(u==t) for v,w,t in zip(sa[i],sb[i],ls)]
                            assert sum(v*t*t for t,v in zip(ls,centre_array(centre)))+sum(v*t*t for t,v in zip(ls,pinned[z*len(ls):]))==q*q
                            return (*centre_array(fixed),*centre_array(centre),z,*pinned)
                        def centre_array(n):return tuple(n[t] for t in ls)
                        rows=tuple(sorted(set([r(ca,cb,cc,sa[1],sb[1],z,hz),r(ca,cc,cb,sa[0],sc[1],y,hy),r(cb,cc,ca,sb[0],sc[0],x,hx)])))
                        pairs.update(rows)
                        groups.add(rows)
        print(idx,q,len(ls),total,ntrip,len(pairs),len(groups),flush=True)
        order={v:j for j,v in enumerate(sorted(pairs))}
        with open("axes"+str(idx)+".txt","w") as g:
            print(q,len(ls),*ls,len(pairs),len(groups),file=g)
            for v in order:print(*v,file=g)
            for gg in sorted(groups):print(len(gg),*(order[v] for v in gg),file=g)
if __name__=="__main__":main()
