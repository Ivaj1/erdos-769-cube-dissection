"""Geometric and modular regression cases for the new arguments."""
from itertools import product
import sys, json, struct, subprocess, collections, pathlib
sys.path.insert(0,"prior")
from controls import verify, bisect, bases, fill
def run(cmd, data=None):
    return subprocess.run(cmd,input=data,stdout=subprocess.PIPE,check=True).stdout
def record(q,p):
    verify(q,p,len(p))
    n=collections.Counter(s for x,y,z,s in p)
    row=[q]+[a for s in sorted(n,reverse=True) for a in (s,n[s])]
    buf=struct.pack("<"+"H"*len(row),*row)
    if q>1:assert run(["./moment",str(len(n))],buf)==buf
    return buf
def parity(q,p):
    # Check active layer counts and volume congruence independently.
    odd=[a for a in p if a[3]%2]
    if q%2 or not odd:return
    assert len(odd)==8 or len(odd)>=16
    assert sum(t[3] for t in odd)%8==0
    for j in range(3):
        for k in range(q):
            assert sum(t[j]<=k<t[j]+t[3] for t in odd)%4==0
def validate():
    extra={}
    data=json.loads(pathlib.Path("positives.json").read_text())
    samples=list(bases().values())+list(data.values())
    for q,p in samples:record(q,p);parity(q,p)
    for k in ("62","64"):
        q,p=bisect(*data[k]);buf=record(q,p);parity(q,p)
        assert len(buf)==38
        assert run(["./control9","3" if k=="62" else "4","20000","300"],buf)==buf
        extra[str(len(p))]=[q,p]
        print("Nine-label schedule and moments",len(p),q)
    rest=[(x,y,z,2) for x,y,z in product((0,2),repeat=3) if y or z]
    separated=rest+[(1,0,0,2)]+[(x,y,z,1)for x,y,z in product((0,3),(0,1),(0,1))]
    compressed=[(x//2,y//2,z//2,1) for x,y,z,t in rest]+[(0,0,0,1),(1,0,0,1)]
    threshold=fill(4,rest)
    for key,q,p in [("separated",4,separated),("compressed",2,compressed),("sixteen",4,threshold)]:
        record(q,p);parity(q,p)
        print(key,q,len(p),sum(s%2 for x,y,z,s in p));extra[key]=[q,p]
    for p in [separated[:-1],separated[:-1]+[separated[0]],separated[:-1]+[(4,0,0,1)]]:
        try:verify(4,p,len(p))
        except ValueError:continue
        raise AssertionError("invalid geometry passed")
    print("Three geometric corruptions rejected")
    pathlib.Path("extra.json").write_text(json.dumps(extra,separators=(",",":"))+"\n")
    # Positive square catalog, also against the new projection sweep.
    from fractions import Fraction
    from math import ceil
    keep=set()
    for line in open("exact.txt"):
        mask,c,f,e,*x=map(int,line.split())
        if c==1:keep.add((f,tuple(sorted(x))))
    hit=[]
    for line in open("prior/reference/fullnet.txt"):
        f,*x=map(int,line.split())
        if len(x)<=10 and ceil(sum(Fraction(f,w)for w in x))<=37:
            assert (f,tuple(sorted(x)))in keep
            hit.append((len(x),f))
    print("Projection positives",hit)
    assert len(hit)==7
    rows=[tuple(map(int,line.split())) for line in open("eventexample.txt")]
    assert [s for x,y,s in rows]==[9,7,5,5,3,3,3,3]
    for i,A in enumerate(rows):
        assert min(A)>=0 and max(A[:2])+A[2]<=16
        for B in rows[:i]:
            assert any(A[k]+A[2]<=B[k] or B[k]+B[2]<=A[k] for k in (0,1))
    for k in range(2):
        for j in range(16):
            v=sum(c[2] for c in rows if c[k]<=j<c[k]+c[2])
            assert v>0 and v<=16 and v%2==0
    assert 2 in [x for x,y,s in rows] and 2 not in [x+s for x,y,s in rows]
    left=[v for v in open("exact.txt")if v not in set(open("sweep.txt"))]
    assert left==['0 8 2 320000 9 7 5 5 3 3 3 3\n']
    print("Additional start at 2 with no expiration and both row checks verified")
if __name__=="__main__":validate()
