"""Check both descents on the incoming scales, one target denominator at a time."""
import os,sys,contextlib,io
from pathlib import Path
from itertools import product,combinations_with_replacement
from fractions import Fraction as F
from functools import cache
from math import gcd,lcm,ceil
from collections import Counter,defaultdict
if not __debug__: raise RuntimeError("assertions required")
base,ref=(Path(p).resolve() for p in sys.argv[1:])
os.chdir(base)
sys.path.insert(0,str(base))
from integrated import envelope # the preceding nine-size bound
def table(p):
    return [tuple(map(int,row.split())) for row in Path(p).read_text().splitlines()]
def cap(b):
    return next((L for z,L in [(3,37),(5,35),(6,33),(10,32)] if b<=z),0)
lifts=table('exact.txt')
for d,b,B,counts in [(16,10,32,{2:3,4:7}),(12,10,32,{2:3,4:7,3:5}),
                     (24,5,35,{2:3,3:5,4:7}),(20,10,32,{2:1,4:1,5:9}),(40,3,37,{2:3,4:4,5:8})]:
    shapes=set()
    for mask,c,f,e,*v in lifts:
        if d%f==0 and c<=b and e<=10000*B and all(sum(x*g%f==0 for x in v)<=u for g,u in counts.items()):
            shapes.add((f,tuple(x//gcd(*v) for x in v)))
    expected=(5,(3,2,2,2,1,1,1,1)) if d%5==0 else (4,(2,2,2,1,1,1,1))
    assert shapes=={expected},(d,shapes)
print("short-path tests",16,12,24,20,40)
C=F(1,2)
def catalog(p,scale):
    return {tuple(sorted(F(x,q*scale) for x in row if x*2!=q*scale)) for q,*row in table(p)}
sq=catalog('fullnet.txt',2)
rect=catalog(ref/'rectangle.txt',2)
single=catalog(ref/'single.txt',1)
assert (len(sq),len(rect),len(single))==(17,8,5)
triples=table('tri.txt')
seed=sorted({(q,tuple(s[::2])) for q,b,*s in triples})
def minimal(rows):
    saved=[]
    for t in sorted(set(rows),key=len):
        z=Counter(t)
        if not any(u<=z for u in saved):saved.append(z)
    return saved
def pair(k,h):
    inventories={3:sq,2:rect,1:single}
    sections=set()
    for j in range(1,4):
        if not j<=h-j<=3:continue
        for a,b in product(inventories[j],inventories[h-j]):
            if sum(C/x for x in a+b)<=k-h:sections.add(tuple(sorted(a+b)))
    for a,b in combinations_with_replacement(sections,2):
        common=Counter(a)&Counter(b)
        for overlap in product(*(range(v+1) for v in common.values())):
            if sum(x*j for x,j in zip(common,overlap))!=4-C*h:continue
            u=Counter(a+b)-Counter(dict(zip(common,overlap)))
            if h+u.total()<=k:yield tuple(sorted(u.elements()))+(C,)*h
@cache
def tower():
    rows=[];units=list(sq)+[()]
    costs={u:sum(C/x for x in u) if u else 47 for u in units}
    for four in combinations_with_replacement(units,4):
        if sum(costs[u] for u in four)>82:continue
        z=Counter(sum(four,()))
        v=tuple(sorted(x for x,n in z.items() for _ in range(ceil(F(n,ceil(4*x))))))
        if sum(x**3 for x in v)<=F(1,4):rows.append(v+(C,)*6)
    return minimal(rows)
def roots(k,second):
    A=defaultdict(list)
    for q,b,*s in triples:
        if q==2 or sum(s[1::2])>k:continue
        i=seed.index((q,tuple(s[::2])))+1
        v=tuple(F(x,q) for x,n in zip(s[::2],s[1::2]) for _ in range(n))
        if v.count(C)<=(1 if second else 4):A[i].append(v)
    for h in ([3,4,5] if second else [5]):A[25-h]=list(pair(k,h))
    S={i:minimal(rows) for i,rows in A.items()}
    S[19]=[z for z in tower() if z.total()<=k]
    for i,U in S.items():
        for u in U:
            q=lcm(*(x.denominator for x in u))
            z=tuple(sorted(int(q*x) for x in u.elements()))
            V=q**3-sum(x**3 for x in z)
            assert V or len(z)!=k
            if V>0:yield i,q,z,V
small=table("best8.txt")
simple=[(8,2,(1,)*4),(17,3,(1,)*5+(2,)),(22,4,(1,)*4+(2,)*3),
        (27,3,(1,)*9),(30,4,(1,)*7+(3,)),(30,5,(1,)*4+(2,)*3+(3,))]
@cache
def choices(n,b,H):
    if n<=cap(b):return {(f,tuple(u)) for _,c,f,e,*u in lifts if c<=b and e<=10000*n and max(u)<=H*f}
    assert n<=30 and (n<29 or b<=(15 if n==29 else 12))
    s={(f,tuple(u)) for _,c,f,e,*u in small if c<=b and e<=10000*n and max(u)<=H*f} if n>=29 else set()
    for low,f,shape in simple:
        if n>=low:
            for a in range(1,b+1):
                if gcd(a,f)==1 and a*max(shape)<=H*f:s.add((f,tuple(a*x for x in shape)))
    return s
@cache
def floor(d,n):
    if n<16 or any(d%k==0 and n<m for k,m in [(3,20),(4,22),(5,30),(6,24),(7,30),(8,26),(11,30),(12,27),(16,29),(24,30)]):return 100
    if d==2:return 100 if n%2 else 6 if n<=20 else 5 if n==22 else 3 if n<=28 else 0
    if d==3:return 18 if n==20 else 8 if n<=23 else 6 if n==24 else 4 if n<=26 else 0
    if n>=30:return 0
    low=8 if d==4 and n<=25 else 0
    val=100
    for cost,f,shape in simple+[(29,2,tuple(range(8)))]:
        if cost>n or d%f:continue
        extra=0 if d==f else min((floor(d//f,m) for m in range(16,n-len(shape)+1)),default=100)
        val=min(val,len(shape)-len(set(shape))+extra)
    return max(low,val)
def bound(d,n,p,f,v,H,second):
    if d==2 and not second and n==22:return 3
    if d in (2,3):return floor(d,n)
    if not second:return 0
    if floor(d,n)>=100:return 100
    lo=8 if d==4 and n<=25 else 0
    for w in (2,3,4,5,6,8,9,10,12):
        if w>=d or d%w:continue
        fixed=[x for x in v if (x*(d//f))%w==0]
        same=len(fixed)-len(set(fixed))
        a=p if d//f%w==0 else len(fixed)
        free=H*(d//w-1)
        loss=min((max(same,z-free)+floor(w,n-z) for z in range(a,n-15) if n-z>=len(v)-len(fixed)),default=100)
        lo=max(lo,loss)
    return lo
@cache
def levels(d,n,b,H,second):
    # Each entry is a Pareto pair (volume in old units, guaranteed label ceiling).
    if d==1:return [(0,0)] if n==0 else []
    if n<16:return []
    if second and ((d==16 and n==29 and b<=10)or(d==12 and n==27 and b<=10)or(d==24 and n==31 and b<=5)
                   or(d==20 and n<=31 and b<=10)or(d==40 and n==34 and b<=3)):return []
    output={}
    for f,v in choices(n,b,H):
        if d%f:continue
        e=d//f
        for p in ([n] if e==1 else range(len(v),n-15)):
            if p<len(v):continue
            tail=levels(e,n-p,b*f,H*f,second)
            if not tail:continue
            limit=n-bound(d,n,p,f,v,H,second)
            if limit<1:continue
            charges=[sum(x**3 for x in v)+(p-len(v))]
            for x in range(1,H*f+1):
                if len(charges)>p-len(v):break
                if x%f and x not in v:charges.append(charges[-1]+x**3-1)
            for y,j in tail:
                for k,cost in enumerate(charges):
                    r=min(limit,k+len(set(v))+j)
                    vol=(cost+y+f**3-1)//f**3
                    output[r]=min(output.get(r,vol),vol)
    return [(v,r)for r,v in output.items()]
def alt(Q,z,k,H):
    free=k-len(z)
    ans=k
    for w in range(2,Q+1):
        if Q%w:continue
        old=[x for x in z if x%w==0];active=[x for x in z if x%w]
        room=len(set(range(w,H+1,w))-set(old))
        high=0
        for m in range(free+1):
            n=m+len(active)
            j=min(m+len(set(active)),n-floor(w,n))
            if j>=len(set(active)):high=max(high,len(set(old))+min(room,free-m)+j)
        ans=min(ans,high)
    return ans
I=dict(table("remaining-high.txt"))
assert len(I)==46 and sum(r-9 for r in I.values())==616 and max(I)==512
assert sorted(q for q,r in I.items() if r==28)==[90,96,108,120]
print("incoming grids 46 pairs 616")
with contextlib.redirect_stdout(io.StringIO()):prev={k:envelope(k) for k in [12,19,26,33,40,47]}
for second in (False,True):
    report=table(ref/('report12.txt' if second else 'report3.txt'))
    top={(k,i,Q):r for k,i,Q,r in report}
    done={}
    for k in [12,19,26,33,40,47]:
        nexts={}
        for Q0 in I:
            mult=2**((47-k)//7)
            if Q0%mult==0:nexts[Q0//mult]=0
        stocks=list(roots(k,second))
        now={}
        for Q in nexts:
            high=Counter()
            if Q%2==0 and Q//2 in done:high[0]=1+done[Q//2]
            for i,q,z,V in stocks:
                if Q%q:continue
                d=Q//q;H=q-z[-1];b=q if i>=19 else q-z[0];t=k-len(z)
                fixed=len(set(z));old=sorted(set(range(1,H+1))-set(z))
                upper=alt(Q,[x*d for x in z],k,H*d) if second else k
                if upper<=high[i]:continue
                for n in ([0] if d==1 else range(16,t+1)):
                    for cost,r in levels(d,n,b,H,second):
                        remaining=V-cost-(t-n)
                        if remaining<0:continue
                        j=0
                        for x in old[:t-n]:
                            remaining-=x**3-1
                            if remaining<0:break
                            j+=1
                        high[i]=max(high[i],min(upper,fixed+r+j))
            check={i:r for i,r in high.items()if r>=7}
            expect={i:r for (K,i,q),r in top.items()if K==k and q==Q}
            assert check==expect,(k,Q,check,expect)
            if high and Q in prev[k]:now[Q]=min(max(high.values()),prev[k][Q])
        done=now
    output={Q:min(r,done.get(Q,0))for Q,r in I.items()if done.get(Q,0)>=10}
    expected=dict(table(ref/('tight12.txt' if second else 'tight3.txt')))
    assert output==expected,(output,expected)
    print("second" if second else "first","grids",len(output),"pairs",sum(r-9 for r in output.values()),"max labels",max(output.values()))
    I=output
for k,i,Q,r in report:
    if k==40 and i==0:assert r<9
    if k==40 and 2*Q in I and top.get((47,0,2*Q),0)>=10 and r>=9:
        assert r+1<=I[2*Q],(k,i,Q,r,I[2*Q])
print("compression caps checked")
