#!/usr/bin/env python3
"""Integer arithmetic for the scale bound, with two equivalent recurrences."""
from math import comb
from functools import lru_cache
K=47
def tree_max(m):
    # Number of columns = m, rank is at most floor(m/2) for the chosen graph.
    if m==4:return 2  # equal fresh sides, geometric improvement
    return max(min(comb(m,h),(2*m)**h//((h+1)*h**h)) for h in range(1,m//2+1))
def feasible(n):
    return [m for m in range(4,13) if m**3<=n*n]
@lru_cache(None)
def down(n):
    if n<8:return (1,())
    return max((tree_max(m)*down(n-m)[0],(m,)+down(n-m)[1]) for m in feasible(n))
if __name__=="__main__":
    if not __debug__:raise RuntimeError('Assertions required')
    assert 47**2>=13**3>46**2 and 14**3>47**2
    for h in (1,2,3):
        assert (47-h)**2+h*h*12**3 > h*h*(47-h)**2
    print('m and local multiplier',[(m,tree_max(m)) for m in range(4,13)])
    u=[1]*8
    for n in range(8,K+1):
        up=max(tree_max(m)*u[j] for m in feasible(n) for j in range(n-m+1))
        assert up==down(n)[0] and up>=u[-1]
        u.append(up)
        print(n,up,down(n)[1])
    assert u[-1]==407347200
