"""Alternative grid calculation from fractional tables, with first-section tests."""
from pathlib import Path
from plane import place,schedule
from functools import cache
from collections import Counter,defaultdict
from itertools import product, combinations_with_replacement
from math import gcd,isqrt
import sys

if not __debug__: raise RuntimeError("Enable Python assertions")
ref=Path(sys.argv[1]); triples=Path(sys.argv[2])
def rows(path):
    for line in path.read_text().splitlines():
        yield tuple(map(int,line.split()))
def readlist(name):
    return {q for q, in rows(ref/name)}

initial=list(rows(triples))
seeds=sorted(set((q,tuple(s[::2])) for q,_,*s in initial))
assert len(initial)==138 and len(seeds)==18
# The table of lifts without the leading completion masks is verified
# separately in lifting.cpp. Recover energy minima for the continuation.
choices=list(rows(ref/'choices.txt'))
mins={}; limit=[0,37,37,37,35,35,33,32,32,32,32]
for mask,c,f,cost,*x in choices:
    m=len(x)
    assert cost==sum(10000*c*f//s for s in x)<=10000*limit[c]
    assert sum(s*s for s in x)%(f*f)==0 and gcd(f,*x)==1
    a=c,m,f
    mins[a]=min(mins.get(a,100),(cost+9999)//10000)
assert {(*p,s) for p,s in mins.items()}==set(rows(ref/'lifts.txt'))
charge=defaultdict(lambda:100)
for m,f,*r in rows(ref/'rank.txt'):
    charge[m,f]=min(charge[m,f],len(set(r)))
heights=defaultdict(lambda:100)
for m,f,h in rows(ref/'ceilings.txt'):
    heights[m,f]=min(heights[m,f],h)
compatible={(m,f):h for m,f,h in rows(ref/'dual.txt')}

def allowed(m,f,t):
    if t<8 or m**3>t*t or (m,f) not in compatible:return False
    if m==9 and t==27 and f!=3:return False
    h=max(heights[m,f],compatible[m,f],-(-m*m//t))
    if h*h>t:return False
    return h*h<m or (t-h*h)**2*(h-1)>=h*(m-h)**3

@cache
def factors(t,b,labels):
    if t<8 or not labels:return frozenset([1])
    if t<=12:return frozenset([1,2])
    out={1}
    for m,f in compatible:
        if not allowed(m,f,t) or charge[m,f]>labels:continue
        if b<=10 and t<=limit[b] and not any(mins.get((c,m,f),100)<=t for c in range(1,b+1)):continue
        out.update(f*n for n in factors(t-m,b*f,labels-charge[m,f]))
    return frozenset(out)

@cache
def sums(target,sizes,caps):
    if not sizes:return [()] if not target else []
    a,*rest=sizes
    return [(k,*v) for k in range(min(caps[0],target//a)+1)
            for v in sums(target-k*a,tuple(rest),caps[1:])]

@cache
def possible_square(q,sizes,stock,old):
    ids=range(len(sizes))
    lines=[r for r in sums(q,sizes,stock) if any(r[:old])]
    only=[r for r in lines if not any(r[old:])]
    if not any(sum(max(0,a[i]+b[i]-stock[i]) for i in ids)<=1 and
               any(a[i]*b[i] for i in ids) for a,b in combinations_with_replacement(only,2)):return False
    for i,s in enumerate(sizes):
        if not stock[i]:continue
        here=[r for r in lines if r[i]]
        if not here or q*max(r[i] for r in here)<stock[i]*s:return False
        for j in ids:
            if 2*s*(min(r[j] for r in here)-(i==j))>min(s,sizes[j])*(stock[j]-(i==j)):return False
        vals={r[i] for r in lines}; reach={0}
        for n in range(1,(q+s-1)//s+1):
            reach={v+x for v in reach for x in vals if v+x<=stock[i]}
            if n>=q//s and stock[i] not in reach:return False
    oldcount=-1
    while oldcount!=len(lines):
        oldcount=len(lines)
        for i,a in enumerate(sizes):
            if not stock[i]:continue
            vals={r[i] for r in lines}; reach={0};good=set()
            for n in range(1,(q+a-1)//a+1):
                if n>=q//a:
                    to_use={x for x in vals if stock[i]-x in reach}
                    if not to_use:return False
                    good.update(to_use)
                reach={u+x for u in reach for x in vals if u+x<=stock[i]}
            lines=[r for r in lines if r[i] in good]
    return place(q,tuple(sorted(((a,n) for a,n in zip(sizes,stock) if n),reverse=True))) and schedule(q,sizes,stock,lines)

@cache
def extra_possible(q,s,base,f,x):
    # A missing completion bit may be relied upon only if the separate
    # line check rules out every possible completion, or retaining that
    # whole lift does not change the resulting bounds.
    xx=Counter(x)
    if set(range(1,q-s[0]+1))-set(s) or len(s)+len(xx)>8:return True
    a=q*q*f*f-sum(u*u for u in x)
    z=tuple(w*f for w in s)
    for n in sums(a,tuple(w*w for w in z),tuple((q//w)**2 for w in s)):
        if sum(max(i,j) for i,j in zip(n,base))+len(x)>47:continue
        if possible_square(q*f,z+tuple(xx),n+tuple(xx.values()),len(s)):return True
    return False

def calculate(test_missing):
    unrestricted=set();nine=defaultdict(set); bound=0;extra=0
    for q,cross,*a in initial:
        s=tuple(a[::2]); n=tuple(a[1::2]); family=1+seeds.index((q,s))
        old=[v for v,b in zip(s,n) for _ in range(b)]
        b=q-min(s)
        for k in (40,47):
            if k==47 and q==2:continue
            bias=int(k==40)
            out=q*(1+bias);t=k-len(old)
            assert b<=10 and t<=limit[b]
            unrestricted.add(out)
            bound=max(bound,min(q-1,len(s)+t)+bias)
            open9=k==47 and family in {3,4,8,9,14,15,18}
            if open9:nine[family].add(q)
            for mask,c,f,cost,*x in choices:
                m=len(x)
                if c>b or cost>t*10000 or not allowed(m,f,t):continue
                if x[0]+f*s[0]>q*f or sum(w*w for w in x)>(q*q-cross)*f*f:continue
                y=[w*f for w in old]+x
                if sum(w**3 for w in y)>(q*f)**3:continue
                if any(j>(q*f//w)**3 for j,w in enumerate(sorted(y,reverse=True),1)):continue
                if q<=6 and not mask&(1<<(family-1)):
                    if not test_missing or not extra_possible(q,s,n,f,tuple(x)):continue
                    extra+=1
                d=len(set(x))
                hi=len(s)+d+t-m
                if t-m<8:hi=min(hi,q*f-1)
                bound=max(bound,hi+bias)
                unrestricted.update(out*f*z for z in factors(t-m,b*f,47))
                left=9-len(s)-d
                if open9 and left>=0:nine[family].update(q*f*z for z in factors(t-m,b*f,left))
    return unrestricted,nine,bound,extra

target=readlist('strong.txt')
target9={i:set(r) for i,*r in rows(ref/'remaining.txt')}
for relaxed in (False,True):
    U,N,top,count=calculate(relaxed)
    print('additional first-row options',count,'widths',len(U),max(U),'labels',top,flush=True)
    print('extra grids',sorted(U-target),'extra for nine',[(i,sorted(r-target9[i])) for i,r in N.items() if r-target9[i]],flush=True)
    assert U==target and N==target9 and top==36
V=set.union(*N.values())
print('nine',[(i,len(N[i]),max(N[i])) for i in sorted(N)])
print('unrestricted and nine, before and after Q >= 16',[(len(x),sum(t>=16 for t in x),max(x)) for x in (U,V)])
assert [(len(x),sum(t>=16 for t in x),max(x)) for x in (U,V)]==[(299,287,7560),(110,102,1008)]
