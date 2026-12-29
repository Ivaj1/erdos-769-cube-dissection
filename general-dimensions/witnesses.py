"""Reconstruct and check linear-combination certificates from the 63 records.
Use a different, rational elimination than the fraction-free sieve.
Input: stdout of sieve.py. Output: one JSON array per canonical matched pair.
"""
import ast
import sys
import json
from math import lcm
from fractions import Fraction
from itertools import combinations
from collections import Counter
from sieve import matches
if not __debug__:raise RuntimeError("Run without -O")
def records(filename):
    lines=open(filename,encoding='utf8').read().splitlines()
    O=[ast.literal_eval(x)for x in lines if x.startswith('((')]
    assert len(O)==63
    return O
def matrix(E,F,v):
    def inc(U,i):
        a,b=U[i]
        return [int(a<=h<b) for h in range(max(q for _,q in U))]
    X=[inc(E,i) for i in range(len(E))]
    M=[x+[-y for y in inc(F,v[i])] for i,x in enumerate(X)]
    return X,M
def check(E,F,v,r,a,b,k,c):
    X,M=matrix(E,F,v)
    assert r[a]!=r[b] and len(c)==len(E) and k>0
    for j in range(len(M[0])):
        target=(X[a][j]-X[b][j])*k if j<len(X[0]) else 0
        assert sum(t*w[j]for t,w in zip(c,M))==target
def prove(E,F,v,r):
    X,M=matrix(E,F,v)
    n=len(E);d=len(M[0])
    U=[list(map(Fraction,row+[int(h==i)for h in range(n)]))for i,row in enumerate(M)]
    piv=[]
    for j in reversed(range(d)):
        i=len(piv)
        w=next((t for t in range(i,n) if U[t][j]),None)
        if w is None:continue
        U[w],U[i]=U[i],U[w]
        U[i]=[x/U[i][j] for x in U[i]]
        for h in range(n):
            if h!=i and U[h][j]:
                U[h]=[x-U[h][j]*y for x,y in zip(U[h],U[i])]
        piv.append(j)
    for a,b in combinations(range(n),2):
        if r[a]==r[b]:continue
        z=[i-j for i,j in zip(X[a],X[b])]+[0]*(d-len(X[0]))
        w=[sum(row[j]*z[p]for p,row in zip(piv,U)) for j in range(d+n)]
        if w[:d]!=z:continue
        k=lcm(*(x.denominator for x in w[d:]))
        c=[int(k*x)for x in w[d:]]
        check(E,F,v,r,a,b,k,c)
        return a,b,k,c
    raise AssertionError('No equality witness')
def generate(O):
    stats=Counter()
    for i,(E,p,r,Y,A) in enumerate(O):
        for j,(F,l,s,Z,B) in enumerate(O):
            if p!=l or len(E)!=len(F):continue
            for v in matches(E,F,r,s,p,A,B):
                a,b,k,c=prove(E,F,v,r)
                print(json.dumps([i,j,v,a,b,k,c],separators=(',',':')))
                stats[len(E),p]+=1
    assert stats=={(8,5):32,(10,7):1024,(10,5):212}
if __name__=='__main__':
    generate(records(sys.argv[1]))
