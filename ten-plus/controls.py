"""Check actual coordinates, deliberate errors and both types of section."""
import json,subprocess,itertools
from collections import Counter
from pathlib import Path
from refine import *
def valid(q,tiles):
    return (sum(t[-1]**3 for t in tiles)==q**3 and
      all(t[-1]>0 and all(0<=a<=q-t[-1] for a in t[:3]) for t in tiles) and
      all(any(a[i]+a[-1]<=b[i] or b[i]+b[-1]<=a[i] for i in range(3)) for a,b in itertools.combinations(tiles,2)))
p=json.loads(Path("positives.json").read_text())
for k,(q,c) in p.items():
    assert int(k)==len(c) and valid(q,c)
    assert not valid(q,c[:-1]) and not valid(q,[c[1]]+c[1:])
    assert not valid(q,[[q,0,0,c[0][3]]]+c[1:])
tiles=[]
for x,y,z in itertools.product([0,2],repeat=3):
    if y==z==0:
        for a,b,c in itertools.product(range(2),repeat=3):tiles.append((x+a,b,c,1))
    else:tiles.append((x,y,z,2))
assert valid(4,tiles) and len(tiles)==22
assert valid(3,[(*p,1)for p in itertools.product(range(3),repeat=3)])
assert len([t for t in tiles if t[-1]%2])==16
def line(q,i,c):
    u=Counter(t[-1] for t in c)
    return " ".join(map(str,[len(c),q,i,*(s for pair in lo(u) for s in pair)]))
s=[line(4,4,tiles),"27 3 2 1 27",line(24,3,p["41"][1])]
bad="40 22 17 10 2 9 1 8 6 7 4 6 10 5 7 4 6 3 2 1 2"
r=subprocess.run(["./layer","20000","200"],input="\n".join(s+[bad])+"\n",text=True,capture_output=True,check=True)
print(r.stdout,end='')
assert r.stdout.splitlines()==s and " hot 0 " in r.stderr
print("positive layers 3, negative 1, no schedule cutoff")
assert len(read("rectangle.txt"))==8
assert len(anticatalog(1))==5
assert len(read("tri.txt"))==138
assert all(any(z%q==0 for z in map(int,open("boards.txt"))) for q,_ in read("tight3.txt")if q%2==0)
assert all(r<9 for (K,i,q),r in top.items() if K==40 and not i)
assert len(read("supports.txt"))==13511
assert all(row(*parse(s.strip()))==s.strip()for s in open("supports.txt"))
assert len(set(open("supports.txt")))==13511
assert (3,(1,))==seeds[1]
print("input and coverage checks passed")

from inputs import seven
b=json.loads((seven/"witnesses.json").read_bytes())
for k in [8,20,38,39,49,51,54]:
    q,t=b[str(k)]
    assert len(t)==k and valid(q,t)
    print("verified",k,q,k%7)
assert {i%7 for i in [8,20,38,39,49,51,54]}==set(range(7))
import weight3
for module in (weight3,w):
 for K in (12,19,26,33,40,47):
    assert not any(sum(h.values())==K and sum(x**3*n for x,n in h.items())==1 for c in module.branches(K).values()for h in c)
print("no complete root lost at zero residual volume")
