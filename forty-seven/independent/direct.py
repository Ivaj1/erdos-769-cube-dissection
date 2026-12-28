"""Direct small-board check, denominator bounds and geometric controls.
Ivaj with OpenAI Codex. Python 3.10+ without optimization.
"""
from pathlib import Path
from math import gcd, isqrt, comb
from itertools import combinations, product
from collections import Counter
import json
import sys
if not __debug__:
    sys.exit("assertions required")

def check_scales():
    def trees(m):
        return 2 if m == 4 else max(min(comb(m,a), (2*m)**a // (a**a*(a+1)))
                                     for a in range(1,1+m//2))
    H = [trees(m) for m in range(4,13)]
    F = [1]*8
    for n in range(8,48):
        F.append(max(trees(m)*max(F[:n-m+1]) for m in range(4,13)
                     if m**3 <= n*n))
    assert F[47] == 407347200
    print("tree bounds",H,"global",F[47])
    def D(t,e):
        return min(3*6**(e-1), isqrt(t**e // e**e))
    u = [1]+[max(int(line.split()[0]) for line in Path(f'states{j}.txt').read_text().splitlines()) for j in range(1,5)]
    for k in (5,6):
        bounds = [u[j]*D(47 if j==0 else 43,k-j) for j in range(k)]
        u.append(max(bounds))
        print("batch bounds",k,bounds)
    assert u==[1,3,9,30,90,540,1620]

def boards(q):
    # Positive multiplicities for a fixed subset of sides. At the final
    # two sizes the linear system has at most one answer.
    def solve(s,used,volume):
        n = 47-used
        if n<len(s) or volume>n*s[0]**3 or volume<n*s[-1]**3:
            return
        a,b=s[:2]
        cap=min((q//a)**3-used,n-len(s)+1)
        if len(s)==2:
            i,j=divmod(volume-n*b**3,a**3-b**3)
            if j==0 and 1<=i<=cap and (q//b)**3>=47:
                yield (a,i,b,n-i)
            return
        for i in range(1,cap+1):
            if volume-i*a**3 < (n-i)*s[-1]**3:
                break
            for tail in solve(s[1:],used+i,volume-i*a**3):
                yield (a,i)+tail
    for r in range(6,q):
        for s in combinations(range(q-1,0,-1),r):
            if s[0]+s[1]>q or gcd(q,*s)!=1 or sum(x**3 for x in s)>q**3:continue
            for pairs in solve(s,0,q**3):
                yield (q,)+pairs

def witnesses(path):
    examples=json.loads(Path(path).read_text())
    for k,(q,tiles) in examples.items():
        assert len(tiles)==int(k)
        covered=set()
        for x,y,z,s in tiles:
            assert 0<s<=q and all(0<=a<=q-s for a in (x,y,z))
            for cell in product(range(x,x+s),range(y,y+s),range(z,z+s)):
                assert cell not in covered
                covered.add(cell)
        assert len(covered)==q**3
    yes=set(map(int,examples))
    bases=[min(k for k in yes if k%7==r) for r in range(7)]
    assert max(bases)-7==47 and {45,46}<=yes
    print("controlled counts", sorted(yes),"residue bases",bases)
    with open('positive.txt','w') as f:
        for k in sorted(yes-{1}):
            q,tiles=examples[str(k)]
            counts=Counter(c[3] for c in tiles)
            print(q,*(x for s in sorted(counts,reverse=True) for x in (s,counts[s])),file=f)

if __name__=="__main__":
    check_scales()
    with open("small-direct.txt","w") as out:
        for q in range(2,16):
            profiles=list(boards(q))
            print("small board",q,len(profiles))
            for p in profiles: print(*p,file=out)
    witnesses(sys.argv[1])
