"""Check visits to starting cases. Supply the directory of generator logs to compare."""
from collections import Counter,defaultdict
from pathlib import Path
from sys import argv
if not __debug__:raise RuntimeError('Assertions required')
here=Path(argv[1])
ref=here/'reference'
def rows(p):
    return [tuple(map(int,line.split())) for line in p.read_text().splitlines()]
tri=defaultdict(set)
for q,b,*v in rows(here.parent/'seven-sizes/reference/tri.txt'):
    tri[q,tuple(v[::2])].add(tuple(v[1::2]))
assert len(tri)==18
elig={q for q,t in rows(ref/'integrated.txt') if q>=16 and t>=9}
prev={j:set(g) for j,*g in rows(ref/'remaining.txt')}
assert len(elig)==52 and set(prev)=={3,4,8,9,14,15,18}
starts={(j,0)for j in prev if j not in (4,8)}|{(4,i)for i in range(3,7)}|{(8,i)for i in range(4,7)}
report={(j,h):(c,n) for j,h,c,s,n in rows(ref/'direct.log')}
assert set(report)==starts
assert (0x0102040810204081<<6)==sum(1<<(7*i+6) for i in range(9))
print('family halves grids minimal_rows calls paths output')
total=Counter()
for j,h in sorted(starts):
    q,s=sorted(tri)[j-1]
    full={v for v in tri[q,s] if 2*s[0]!=q or v[0]<=6}
    if h:
        assert s[0]*2==q
        full={(h,*v[1:]) for v in full if v[0]<=h}
    minimal={v for v in full if not any(all(x<=y for x,y in zip(w,v)) for w in full-{v})}
    assert all(any(all(x<=y for x,y in zip(w,v)) for w in minimal) for v in full)
    grids=prev[j]&elig
    assert all(Q%q==0 and Q<=512 for Q in grids)
    assert all(2<=len(v)<=4 and sum(v)>=10 for v in minimal)
    wanted=Counter((Q,sum(v))for Q in grids for v in minimal)
    assert max(sum((Q//q)%d==0 for d in range(2,Q//q+1)) for Q in grids)<=36
    tag=str(j)+(str(h) if h else '')
    c,n=report[j,h]
    if len(argv)>2:
        records=[r.split() for r in (Path(argv[2])/('p'+tag+'.log')).read_text().splitlines()]
        visits=[r for r in records if r[0]=='grid' and r[2]=='K']
        assert Counter((int(r[1]),int(r[3])) for r in visits)==wanted
        assert sum(int(r[5])for r in visits)==c
        assert records[-1][0]=='end' and int(records[-1][-2])==n
    print(j,h,len(grids),len(minimal),sum(wanted.values()),c,n)
    total.update(calls=sum(wanted.values()),paths=c,output=n)
assert total['output']==98708
print('sum',total['calls'],total['paths'],total['output'])
