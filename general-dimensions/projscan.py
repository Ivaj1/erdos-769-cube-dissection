"""Inventory of one axis of a section. All times are coordinate ranks."""
from collections import Counter
def orders(m,cut=None):
    def emit(t,rem,live,edges):
        if cut and edges:
            # Only closed intervals have fixed endpoints. Every other
            # interval still costs at least one, regardless of its end.
            if rem+len(live)+sum(x*x for x in widths(edges))>=cut:return
        if rem+len(live)==0:
            yield tuple(edges)
            return
        # choose a submultiset of live starts for ending at t
        sizes=Counter(live)
        from itertools import product
        for mult in product(*(range(n+1)for n in sizes.values())):
            exp=[a for a,b in zip(sizes,mult)for _ in range(b)]
            stay=[a for a,b in zip(sizes,mult)for _ in range(sizes[a]-b)]
            for new in range(max(0,2-len(exp)),min(rem,5-len(stay))+1):
                if len(stay)+new==1:continue
                yield from emit(t+1,rem-new,stay+[t]*new,edges+[(a,t)for a in exp])
    yield from emit(0,m,[],[])
def widths(E):
 # longest chain of disjoint projected intervals in each span
 out=[]
 for a,b in E:
    L=a;n=0
    for x,y in E:
        if y>b:break
        if x>=L:n+=1;L=y
    out.append(n)
 return out
def ranked(E):
 V=max(b for a,b in E)+1
 z=[None]*V
 for i in range(V):
    if z[i]!=None:continue
    z[i]=0
    while True:
        ok=True
        for a,b in E:
            if z[a]==None and z[b]!=None:z[a]=z[b]-1;ok=False
            if z[b]==None and z[a]!=None:z[b]=z[a]+1;ok=False
            if z[b]!=None and z[a]!=None and z[b]-z[a]!=1:return False
        if ok:break
 return True
def raw_count(m):
    # Optional independent count of all orders before the width test.
    from functools import lru_cache
    from itertools import product
    @lru_cache(None)
    def f(rem,groups):
        if rem==0 and not groups:return 1
        total=0
        for exp in product(*(range(g+1)for g in groups)):
            stay=tuple(g-e for g,e in zip(groups,exp)if g!=e)
            for new in range(max(0,2-sum(exp)),min(rem,5-sum(stay))+1):
                if sum(stay)+new==1:continue
                total+=f(rem-new,stay+((new,)if new else ()))
        return total
    return f(m,())
