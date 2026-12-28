from pathlib import Path
from collections import defaultdict
for i in range(3,19):
    fin=open(f'axes{i}.txt')
    q,k,*a=map(int,fin.readline().split())
    s=a[:-2];n,l=a[-2:]
    R=[tuple(map(int,fin.readline().split())) for _ in range(n)]
    G=[tuple(map(int,fin.readline().split()))[1:] for _ in range(l)]
    def reduce(v):
        pin=v[2*k+1:]
        back=sum((pin[j*k:(j+1)*k] for j in range(q-1,-1,-1)),())
        return v[:2*k]+min(pin,back)
    red=[reduce(v) for v in R]
    GG=set(frozenset(red[u] for u in g) for g in G)
    res=[]
    while GG:
        votes=defaultdict(int)
        for g in GG:
            for v in g:votes[v]+=1 if len(g)>1 else 100000
        best=max(votes,key=lambda v:(votes[v],sum(a*b**3 for a,b in zip(v,s)),v))
        GG={g for g in GG if best not in g}
        res.append(best)
    print(i,len(res))
    with open(f'rule{i}.txt','w')as f:
        print(q,k,*s,len(res),file=f)
        for v in res:print(*v,file=f)
