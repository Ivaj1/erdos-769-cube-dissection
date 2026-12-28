#!/usr/bin/env python3
"""All primitive board sizes up to a stated cutoff. Independent of generate.cpp."""
from regression import inventories, sparse
from collections import Counter
import math
import sys
def main():
    maximum=int(sys.argv[1]) if len(sys.argv)>1 else 15
    for q in range(1,maximum+1):
        counts=Counter()
        for n in inventories(q):
            d=sparse(n)
            if len(d)<6 or sum(sorted(d)[-2:])>q or math.gcd(q,*d)!=1:continue
            counts[len(d)]+=1
            print(q,*(x for s in reversed(d) for x in (s,d[s])))
        print(q,sorted(counts.items()),file=sys.stderr)
if __name__=="__main__":main()
