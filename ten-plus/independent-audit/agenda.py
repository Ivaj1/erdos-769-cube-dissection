"""Build the complete positioned workload from the emitted stocks."""
from pathlib import Path
from sys import argv
from collections import Counter,defaultdict
import gzip,math
if not __debug__:raise RuntimeError('enable assertions')
base,archive,out=map(Path,argv[1:])
def entries(filename):
    p=archive/filename
    txt=gzip.open(p,'rt') if p.suffix=='.gz' else open(p)
    for line in txt:yield tuple(map(int,line.split()))
def read(stem):return set(entries(stem+'.txt'))
def write(name,rows):
    with open(out/name,'w')as f:
        for t in sorted(rows,key=lambda t:(t[2],t[1],t[0],t[3:])):
            print(*t,file=f)
def multiset(stock):
    n=stock[4]
    return list(x for x,m in zip(stock[5:5+2*n:2],stock[6:5+2*n:2]) for _ in range(m))
frozen,new=read("before-supports"),read("supports")
delta=new-frozen
reject={r for r in delta if sum(sorted(multiset(r),reverse=True)[:2])>r[1]}
carry={r[1:] for r in entries("g96-9-pend.txt")}
print('frozen corrected overlap new separated carried',len(frozen),len(new),len(frozen&new),len(delta),len(reject),len(carry))
assert [len(v) for v in (frozen,new,frozen&new,delta,reject,carry)]==[9796,13511,9643,3868,3809,1]
assert next(iter(carry))[1:3]==(96,9)
assert read('correction')==(delta-reject)|carry
assert not read('correction-pend') and not read('correction-stock')
groups=defaultdict(list)
for l in (base/'tri.txt').read_text().splitlines():
    q,b,*a=map(int,l.split());groups[q,tuple(a[::2])].append(a[1::2])
tables={}
for i,((q,s),vectors) in enumerate(sorted(groups.items()),1):
    for Q in range(q,121,q):
        tables.setdefault(Q,[]).append((i,[tuple((x*(Q//q),k)for x,k in zip(s,v)) for v in vectors]))
assert len(groups)==18 and sum(map(len,groups.values()))==138
files='cap.txt second.txt ref-stock.txt repeat-stock.txt sixty-stock.txt rr72-stock.txt late72-stock.txt hi80-stock.txt hi96-stock.txt hi120-stock.txt last80-stock.gz end80-stock.gz g96-3-stock.gz g96-9-stock.gz g96-19-stock.gz correction-stock.txt'.split()
stocks=set()
for p in files: stocks.update(entries(p))
assert len(stocks)==184365
active=set();seen=set();skip=0
for r in stocks:
    K,Q,i,*v=r
    s,n=v[::2],v[1::2]
    assert K in (40,47)and len(s)==len(n)and all(m>0 for m in n) and s==sorted(set(s),reverse=True) and sum(n)==K
    assert 0<s[-1]<=s[0]<Q and math.gcd(Q,*s)==1 and sum(x**3*c for x,c in zip(s,n))==Q**3
    assert (9 if K==40 else 10)<=len(s)<=23
    values=dict(zip(s,n));seen.add((K,Q,*v))
    matches=[]
    for j,items in tables[Q]:
        if i<=18 and j!=i:continue
        if any(all(values.get(x,0)>=m for x,m in vec) for vec in items):
            matches.append(j)
            assert 2<=j<=18
            active.add((K,Q,j,*v))
    if not matches:assert 19<=i<=22;skip+=1
print('labelled stocks, unlabelled, no triple, positioned',len(stocks),len(seen),skip,len(active))
assert len(active)==185797
done=set()
for batch in 'forty heap large add tail60 more72 new80 new96 new120 g96-3 g96-9 g96-19 last80 end80 deep'.split():
    if batch in ('last80','end80'):a=set(entries(batch+'-stock.gz'))
    else:a=read(batch if batch=='deep' else batch+'-group')
    assert a<=active
    for mark in ('bc' if batch=='deep' else 'abc'):
        name=batch+'-'+mark
        if not (archive/(name+'.txt')).is_file():break
        b=read(name)
        assert b<=a
        done|=a-b;a=b
print('unaccounted',len(active-done))
assert done==active
write('positioned.txt',active)
two=read('deep-b')
assert len(two)==2 and {r[2] for r in two}=={4,18} and len({r[3:]for r in two})==1
assert two<=active and not read('deep-c') and (not (archive/'unmemo.txt').is_file() or not read('unmemo'))
print('deep final records',sorted(r[:3]for r in two))
print('by family',sorted(Counter(r[2]for r in active).items()))
