#!/usr/bin/env python3
"""The reviewers' counterexample to straight-line rank, outside the 47 cutoff."""
from itertools import product,combinations
from collections import Counter
from controls import fill,verify
def determinant(u,v,w):
    a,b,c=u
    d,e,f=v
    g,h,i=w
    return a*(e*i-f*h)+b*(f*g-d*i)+c*(d*h-e*g)
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    pieces=fill(6,[(*p,3 if sum(p)%2==0 else 2) for p in product((0,3),repeat=3)])
    verify(6,pieces,84)
    assert Counter(c[3] for c in pieces)=={3:4,2:4,1:76}
    lines=set()
    paths=set()
    for axis in range(3):
        others=[j for j in range(3) if j!=axis]
        for p in product(range(6),repeat=2):
            n=Counter(c[3] for c in pieces if all(c[j]<=k<c[j]+c[3] for j,k in zip(others,p)))
            lines.add((n[3],n[2],n[1]))
        start=[set() for _ in range(7)]
        start[0].add((0,0,0))
        for t in range(6):
            for x in {c[3] for c in pieces if c[axis]==t}:
                for u in start[t]:
                    a=list(u)
                    a[3-x]+=1
                    start[t+x].add(tuple(a))
        paths.update(start[6])
    assert lines=={(1,1,1),(1,0,3)}
    assert lines<=paths
    assert any(determinant(*b) for b in combinations(paths,3))
    print('types on straight lines',sorted(lines),'rank 2')
    print('types on directed paths',sorted(paths),'rank 3')
if __name__=='__main__':main()
