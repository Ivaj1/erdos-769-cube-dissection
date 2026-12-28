"""Check all compatible nonuniform families for 20,21,22,24, 10 to 12 labels."""
from collections import Counter, defaultdict
from pathlib import Path
from struct import pack, iter_unpack
from subprocess import run,PIPE
A=defaultdict(list)
for line in open('tri.txt'):
    q,B,*z=map(int,line.split())
    A[(q,tuple(z[::2]))].append(z[1::2])
assert sorted(A)[:2]==[(2,(1,)),(3,(1,))]
assert [q for q,t in sorted(A) if len(t)==1]==[2,3]
cases=defaultdict(list)
no=Counter()
from itertools import chain
for line in chain(open('tiny.txt'),open('tiny24.txt')):
    Q,*z=map(int,line.split());r=len(z)//2
    assert Q in (20,21,22,24) and 10<=r<=12
    v=dict(zip(z[::2],z[1::2]))
    hit=False
    for idx,k in enumerate(sorted(A),1):
        q,s=k
        if Q%q or idx<3:continue
        if any(all(v.get(y*(Q//q),0)>=n for y,n in zip(s,t))for t in A[k]):
            hit=True;cases[Q,r,idx].append(pack('<'+str(1+2*r)+'H',Q,*z))
    if not hit:no[Q]+=1
print('No nonuniform support',no)
tot=[0]*4
with open('tail24.txt','w')as fout:
    for (Q,r,j),a in sorted(cases.items()):
        data=b''.join(a)
        n=2+4*r
        counts=[len(a)]
        for lim,b in [(300,45),(20000,200),(350000,900)]:
            if data:data=run(['./check'+str(r),str(j),str(lim),str(b)],input=data,stdout=PIPE,check=True).stdout
            assert len(data)%n==0
            counts.append(len(data)//n)
        print(Q,r,j,*counts,flush=True)
        tot=[x+y for x,y in zip(tot,counts)]
        for row in iter_unpack('<'+str(1+2*r)+'H',data):print(j,*row,file=fout)
print('All tests',*tot)
assert tot[-1]==0
assert [int(l.split()[0]) for l in open('integrated.txt') if int(l.split()[1])>=10 and int(l.split()[0])<=24]==[20,21,22,24]
keep=[line for line in open('integrated.txt') if int(line.split()[1])>=10 and int(line.split()[0])>24]
assert len(keep)==46
Path('remaining-high.txt').write_text(''.join(keep))
