"""Independent pairing pass. Try every residue-compatible labelled permutation.
Read 63 records and integer certificates. Do not use the sieve matching code.
"""
import sys
import json
import ast
from collections import Counter
from itertools import permutations, product
from math import factorial,prod
if not __debug__:raise RuntimeError('Use assertions')
def intervals(E):
    levels=sorted(set(E))
    return [levels.index(e)for e in E]
def key(X,Y,v):
    # A simple bipartite graph. X,Y are indices of distinct intervals.
    return tuple(sorted(10*X[i]+Y[j]for i,j in enumerate(v)))
def claims(O,filename):
    out={}
    for line in open(filename):
        i,j,v,a,b,k,c=json.loads(line)
        E,p,r,_,A=O[i];F,q,s,_,B=O[j]
        n=len(E)
        assert n==len(F)==len(c) and p==q and sorted(v)==list(range(n))
        assert r[a]!=r[b] and k>0
        # Check both blocks of the integer combination without row reduction.
        for h in range(E[-1][1]):
            live=[l for l,(x,y)in enumerate(E) if x<=h<y]
            assert sum(c[l] for l in live)==k*((a in live)-(b in live))
        for h in range(F[-1][1]):
            assert sum(c[l]for l in range(n) if F[v[l]][0]<=h<F[v[l]][1])==0
        k1=key(intervals(E),intervals(F),v)
        assert len(set(k1))==n
        d=out.setdefault((i,j),{})
        assert k1 not in d
        d[k1]=prod(factorial(t)for t in [*Counter(E).values(),*Counter(F).values()])
    assert sum(map(len,out.values()))==1268
    return out
def strips(E):
    return {tuple(i for i,(a,b)in enumerate(E) if a<=h<b) for h in range(E[-1][1])}-{()}
def vectors(r,s,p):
    for w in range(1,p):
        u=[a*w%p for a in r]
        if Counter(u)!=Counter(s):continue
        groups=sorted(set(s))
        I=[i for g in groups for i,a in enumerate(u)if a==g]
        for slices in product(*(permutations([j for j,a in enumerate(s)if a==g])for g in groups)):
            v=[0]*len(s)
            for i,j in zip(I,(j for part in slices for j in part)):v[i]=j
            yield v
def admissible(rows,v,options):
    for t in rows:
        mask=0
        for i in t:mask|=1<<v[i]
        if mask not in options:return False
    return True
def main():
    O=[ast.literal_eval(x)for x in open(sys.argv[1]) if x.startswith('((')]
    assert len(O)==63
    W=claims(O,sys.argv[2])
    found=Counter()
    for i,(E,p,r,_,A)in enumerate(O):
        for j,(F,q,s,_,B)in enumerate(O):
            if len(E)!=len(F)or p!=q:continue
            R=sorted(strips(E));S=sorted(strips(F))
            AA={sum(1<<h for h in mask) for mask in A}
            BB={sum(1<<h for h in mask) for mask in B}
            X=intervals(E);Y=intervals(F)
            for v in vectors(r,s,p):
                if not admissible(R,v,BB):continue
                inv=[0]*len(F)
                for h,l in enumerate(v):inv[l]=h
                if not admissible(S,inv,AA):continue
                W[i,j][key(X,Y,v)]-=1
                found[len(E),p]+=1
    assert all(z==0 for d in W.values()for z in d.values())
    print('Checked 1268 integer identities.')
    print('Labelled matches verified',sorted(found.items()))
    print('Total',sum(found.values()),'unmatched 0')
if __name__=='__main__':main()
