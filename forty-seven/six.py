#!/usr/bin/env python3
"""Check the rank-weighted bound, using only catalogs of genuine prefixes."""
from math import isqrt
def d(T,e):
    return min(3*6**(e-1),isqrt(T**e//e**e))
if __name__=="__main__":
    if not __debug__:raise RuntimeError('Assertions required')
    prefix=[1,3]
    for j in range(2,5):
        with open('catalog%d.txt'%j) as stream:
            prefix.append(max(int(row.split()[0]) for row in stream))
    assert prefix==[1,3,9,30,90]
    for T in (47,43):print('D',T,[d(T,e) for e in range(1,7)])
    for k in (5,6):
        x=[prefix[j]*d(47 if j==0 else 43,k-j) for j in range(k)]
        prefix.append(max(x))
        print(k,x,max(x))
    assert prefix[5:]==[540,1620]
