"""Positive controls for the threshold discussion, separate from exclusion."""
import json,sys
from itertools import product
if not __debug__:raise RuntimeError('Assertions required')
def verify(n,q,boxes):
    assert len(boxes)==n
    cells=set()
    for x,y,z,s in boxes:
        assert all(type(v) is int for v in (x,y,z,s))
        assert s>0 and min(x,y,z)>=0 and max(x,y,z)+s<=q
        for point in product(range(x,x+s),range(y,y+s),range(z,z+s)):
            assert point not in cells
            cells.add(point)
    assert len(cells)==q**3
    print('covered',q,'pieces',n)
def split(boxes):
    boxes=list(boxes)
    p=next(b for b in boxes if b[3]==2)
    boxes.remove(p)
    return boxes+[(p[0]+x,p[1]+y,p[2]+z,1) for x,y,z in product(range(2),repeat=3)]
with open(sys.argv[1]) as f:examples=json.load(f)
for n in (45,46,49,51,54):
    q,stock=examples[str(n)]
    verify(n,q,stock)
    if n<47:verify(n+7,q,split(stock))
stock=[(x,y,z,2) for x,y,z in product(range(0,6,2),repeat=3)]
for _ in range(3):stock=split(stock)
verify(48,6,stock)
stock=[(0,0,0,2),(2,2,2,2)]
stock.extend((*p,1) for p in product(range(4),repeat=3) if min(p)<2<=max(p))
verify(50,4,stock)
