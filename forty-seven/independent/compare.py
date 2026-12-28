from pathlib import Path
import sys
ref=Path(sys.argv[1])
def canonical(p):
    rows=[tuple(map(int,l.split())) for l in p.read_text().splitlines()]
    assert len(set(rows))==len(rows),p
    return set(rows)
for own,arch in [(f'states{i}',f'catalog{i}') for i in [2,3,4,5]]+[('all','profiles'),('small-direct','small')]:
    a=canonical(Path(own+'.txt'))
    b=canonical(ref/(arch+'.txt'))
    print(arch,'independent',len(a),'reference',len(b),'symmetric difference',len(a^b))
    assert a==b
    if own=='all':
        assert {k:sum(len(l)==2*k+1 for l in a) for k in (3,4,5)} == {3:5,4:300,5:21637}
    if own=='small-direct':
        assert len(a)==6129
