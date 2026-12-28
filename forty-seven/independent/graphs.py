"""Check both contracted incidence matrices on the supplied witnesses.
Ivaj with OpenAI Codex. These examples illustrate the proof on pages 4–5.
"""
from collections import Counter
from math import gcd
from pathlib import Path
import json
import sys
if not __debug__:
    sys.exit("assertions required")

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def det(matrix):
    a=[row.copy() for row in matrix]
    prev=1
    for i in range(len(a)-1):
        # The matrix here must be positive definite.
        pivot=a[i][i]
        assert pivot>0
        for j in range(i+1,len(a)):
            for k in range(i+1,len(a)):
                a[j][k],remainder=divmod(a[j][k]*pivot-a[i][k]*a[j][i],prev)
                assert remainder==0
        prev=pivot
    return a[-1][-1]

def incidence(q,board,tiles,axis):
    # q is the trial denominator, board is the scale of these coordinates.
    vertices={x for t in tiles for x in (t[axis],t[axis]+t[3])}
    group={x:x for x in vertices}
    def merge(a,b):
        u,v=group[a],group[b]
        assert (u-v)*q%board==0
        for z in group:
            if group[z]==v:
                group[z]=u
    merge(0,board)
    for t in tiles:
        if not t[3]*q%board:merge(t[axis],t[axis]+t[3])
    reps=sorted(set(group.values()))
    fresh=[t for t in tiles if t[3]*q%board]
    b=[[int(group[t[axis]+t[3]]==x)-int(group[t[axis]]==x)
        for t in fresh] for x in reps]
    assert all(dot(col,col)==2 for col in zip(*b))
    assert all(dot(row,[t[3] for t in fresh])==0 for row in b)
    assert all((dot(col,reps)-t[3])*q%board==0 for col,t in zip(zip(*b),fresh))
    return b

def run(name):
    tested=Counter()
    for board,cubes in json.loads(Path(name).read_text()).values():
        for axis in range(3):
            cuts=sorted({x for t in cubes for x in (t[axis],t[axis]+t[3])})
            for pos in cuts[:-1]:
                tiles=[t for t in cubes if t[axis]<=pos<t[axis]+t[3]]
                for q in range(1,board):
                    if board%q:continue
                    fresh=[t[3] for t in tiles if t[3]*q%board]
                    if not fresh:continue
                    b,c=[incidence(q,board,tiles,(axis+j)%3) for j in (1,2)]
                    assert all(dot(u,v)==0 for u in b for v in c)
                    d=min([b,c],key=len)[:-1]
                    m,a=len(fresh),len(d)
                    assert 1<=a<=m//2 and m>=4
                    tau=det([[dot(u,v) for v in d] for u in d])
                    assert tau>0 and all(tau*q*s%board==0 for s in fresh)
                    assert (a+1)*tau*a**a<=(2*m)**a
                    if m==4:assert len(set(fresh))==1 and 2*q*fresh[0]%board==0
                    tested[m]+=1
    assert tested[4]>0 and len(tested)>1
    print("contracted graph examples", sum(tested.values()),"including",tested[4],"with four fresh squares")

if __name__=="__main__":
    run(sys.argv[1])
