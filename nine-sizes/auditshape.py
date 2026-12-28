"""Machine checks for the case split on pages 11 to 14."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from math import ceil
import rays, rays6, rays9
def lines(path):
    return [tuple(map(int,line.split())) for line in open(path)]
@lru_cache(None)
def coefficients(m,X,Y):return rays.rays(m,X,Y)
def classify(module,src,log):
    out=Counter()
    labels=[]
    for row,stats in zip(lines(src),open(log),strict=False):
        m,f,*s=row
        a,b,count,steps,cut,n,k,timed=map(int,stats.split()[:8])
        assert (a,b)==(m,f)and cut==0 and timed==0
        labels.extend([tuple(sorted(s))]*count)
    allpairs=list(module.read())
    assert len(allpairs)==len(labels)
    for (m,f,X,Y),r in zip(allpairs,labels):
        R=coefficients(m,X,Y)
        forms=[tuple(z[i] for z in R) for i in range(m)]
        if any(not any(t)for t in forms):
            out['zero']+=1
            continue
        if len(set(zip(forms,r)))>len(set(forms)):
            out['residue']+=1
            continue
        if len(R)>1:
            # The one remaining two-ray case of page 12. The larger
            # projection is 3a+6b. The reciprocal bound exceeds 30.
            c=rays.canon(R)
            assert (m,f)==(8,5)
            assert c[:m]==((0,1),)*2+((1,1),)*2+((1,2),)*2+((1,3),)*2
            assert c[m:] in (((2,3),(5,6)),((3,2),(6,5)))
            out['cost']+=1
            continue
        y=sorted(R[0][:m])
        assert y[0]==1
        assert sum(i*i for i in y)==f*f
        assert max(R[0][-2:])==f
        t=ceil(sum(Fraction(f,x) for x in y))
        assert (tuple(y),t)=={
            (6,3):((1,)*5+(2,),17),
            (7,4):((1,)*4+(2,)*3,22),
            (8,4):((1,)*7+(3,),30),
            (8,5):((1,)*4+(2,2,2,3),30),
            (9,3):((1,)*9,27)}[m,f]
        out['homogeneous']+=1
    print(src,len(allpairs),len(set(allpairs)),sorted(out.items()))
assert sorted(lines('all6.txt'))==sorted((6,3)+(1,)*i+(2,)*(6-i)for i in range(7))
assert sorted(lines('s9.txt'))==sorted((9,3)+(1,)*i+(2,)*(9-i)for i in range(10))
classify(rays,'surviving.txt','pairs.log')
classify(rays6,'all6.txt','pairs6.log')
classify(rays9,'s9.txt','pairs9.log')
assert all(all(y==u[0] for y in u) and len(u)==9 and f==3 for mask,c,f,low,*u in lines('p9L.txt'))
assert len(lines('p9L.txt'))==8 and len(lines('best8.txt'))==4
F=lines('integrated.txt')
assert len(F)==65 and sum(r>=9 for q,r in F)==52 and sum(r>=10 for q,r in F)==50
assert max(q for q,r in F)==512 and max(r for q,r in F)==28
assert [q for q,r in F if r>=28]==[90,96,108,120]
print('Joint bounds checked')
