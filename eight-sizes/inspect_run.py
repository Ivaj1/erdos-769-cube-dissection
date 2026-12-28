"""Check saved arithmetic and terminal inputs. Replays give the actual enumeration."""
from pathlib import Path
from math import gcd
import json,sys
sys.path.insert(0,"prior")
from controls import verify
p=Path(sys.argv[1])
def rows(file,n,r):
    out=[]
    for row in (p/file).read_text().splitlines():
        q,*z=map(int,row.split())
        assert len(z)==2*r and gcd(q,*z[::2])==1
        assert sum(z[1::2])==n and all(a>0 for a in z)
        assert sum(t**3*c for t,c in zip(z[::2],z[1::2]))==q**3
        out.append((q,*z))
    assert sorted(set(out))==out
    return out
front=rows("before.txt",47,8)
terminal=rows("terminal.txt",47,8)
assert len(front)==411 and len(terminal)==5 and set(terminal)<=set(front)
assert len(rows("aux28.txt",28,9))==726
assert len(rows("aux33.txt",33,7))==1003
assert len(rows("forty/thirds.txt",40,8))==1207
assert len(rows("forty/terminal.txt",40,8))==1
assert not rows("nine/terminal.txt",47,9)
for k,(q,cubes) in json.loads((p/"positives.json").read_text()).items():
    verify(q,cubes,int(k))
totals=[list(map(int,row.split()[:9]))for row in (p/"census8.txt").read_text().splitlines()]
assert [row[2] for row in totals]==list(range(3,19))
assert [sum(row[j]for row in totals)for j in (3,6,7,8)]==[3238919,400586,441,6]
assert max(row[4]for row in totals)==448

import hashlib
pub={f:d for d,f in (v.split() for v in Path("published.sha256").read_text().splitlines())}
for f in ["anchors.py","network.cpp","filter.cpp","controls.py","reference/tri.txt","reference/fullnet.txt","reference/s28-8.txt","reference/s40-7.txt"]:
    assert hashlib.sha256((Path("prior")/f).read_bytes()).hexdigest()==pub[f]
assert hashlib.sha256(Path("alternative.cpp").read_bytes()).hexdigest()==pub["independent-audit/layers.cpp"]
nine=[list(map(int,v.split()[:8]))for v in (p/"census.txt").read_text().splitlines()if v.startswith("47 9 ")]
assert len(nine)==9 and sum(a[3] for a in nine)==1263173 and not sum(a[7] for a in nine)
print("Checked saved profile arithmetic, census and positive geometries.")
