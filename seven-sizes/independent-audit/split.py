"""Split the 47/7 inventory, including every seven-half reduction."""
from pathlib import Path
from math import gcd
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
ref=Path(sys.argv[1])
small=set((ref/'s40-6.txt').read_text().splitlines())
assert len(small)==5191
counts=[0,0,0]
matches=0
with open('low','w') as low, open('high','w') as high, open('reduced','w') as reduced:
    for line in sys.stdin:
        a=line.split()
        assert len(a)==15
        q,x,n=map(int,a[:3])
        if 2*x==q and n==7:
            counts[0]+=1
            b=tuple(map(int,a[3:]))
            assert sum(b[1::2])==40 and gcd(x,*b[::2])==1 and x>b[0]
            assert sum(u**3*v for u,v in zip(b[::2],b[1::2]))==x**3
            image=' '.join(a[1:2]+a[3:])
            print(image,file=reduced)
            matches+=(image in small)
        elif q<=55:
            counts[1]+=1
            low.write(line)
        else:
            counts[2]+=1
            high.write(line)
assert matches==4112 and counts==[30395,211151,218037] and sum(counts)==459583
print("47/7 distinct",sum(counts),"seven halves",counts[0],"of which in 40/6 list",matches)
print("Direct inputs Q <= 55 and Q > 55",*counts[1:])
