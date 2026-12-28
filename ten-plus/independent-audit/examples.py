"""Read actual integer witnesses and check cheap triples against positioned rules."""
from collections import Counter
from pathlib import Path
from math import gcd
from itertools import product,combinations
from fractions import Fraction as F
import sys,json
if not __debug__:raise RuntimeError('enable assertions')
base=Path(sys.argv[1]);out=Path(sys.argv[2])
examples=json.loads((base.parent/'seven-sizes/reference/witnesses.json').read_text())
rules={}
for i in range(2,19):
    h,*rows=[tuple(map(int,s.split()))for s in (base/f'rule{i}.txt').read_text().splitlines()]
    q,r,*s=h
    assert len(rows)==s.pop() and len(s)==r
    assert all(len(t)==r*(2+q) for t in rows)
    rules[q,tuple(s)]=i,set(rows)
def check(q,tiles):
    if any(s<=0 or min(a)<0 or max(a)+s>q for *a,s in tiles):return False
    return sum(s**3 for *_,s in tiles)==q**3 and all(any(a[j]+a[-1]<=b[j] or b[j]+b[-1]<=a[j] for j in range(3)) for a,b in combinations(tiles,2))
trials=0
accepted=set()
for k,(Q,tiles) in examples.items():
    if int(k)>47:continue
    assert check(Q,tiles) and len(tiles)==int(k)
    assert not check(Q,tiles[:-1]) and not check(Q,tiles+[tiles[0]])
    def sides(indices):return Counter(tiles[i][3]for i in indices)
    def planes(j):
        return {frozenset(i for i,a in enumerate(tiles) if a[j]<=t<a[j]+a[-1]) for t in range(Q)}
    allplanes=[planes(i) for i in range(3)]
    low=[[v for v in planes if sum(F(Q,tiles[t][3])for t in v)<=int(k)] for planes in allplanes]
    assert all(low)
    for a,b,c in product(*low):
        abc=a|b|c
        actual=sorted(sides(abc),reverse=True)
        g=gcd(Q,*actual)
        if Q//g<=2:continue
        key=Q//g,tuple(s//g for s in actual)
        label,table=rules[key]
        def code(group):
            h=sides(group)
            return tuple(h[s] for s in actual)
        def match(axis,fix):
            state=code(fix)+code(abc-fix)
            rows=[code([u for u in fix if tiles[u][axis]<=j<tiles[u][axis]+tiles[u][-1]]) for j in range(Q)]
            assert all(rows[j]==rows[j//g*g] for j in range(Q))
            return any(state+sum(r[::g],()) in table for r in (rows,rows[::-1]))
        assert any(match(j,fix)for j,fix in enumerate((b|c,a|c,a|b))),(k,label,actual)
        trials+=1
        z=sides(range(len(tiles)))
        accepted.add((int(k),Q,label,*sum(sorted(z.items(),reverse=True),())))
print("matched non-half triples",trials,"labelled witness records",len(accepted),"families",sorted({r[2] for r in accepted}))
out.write_text(''.join(' '.join(map(str,v))+'\n'for v in sorted(accepted)))
