"""Endpoint certificates for Theorem A. Python integer and Fraction only.
The analytic proof, including monotonicity, is in Manuscript.txt.
Use Python 3.10+ with assertions enabled.
"""
from fractions import Fraction as F
from itertools import product
from math import comb
if not __debug__:
    raise RuntimeError('Run without -O')
def exp_bounds(x,n=38):
    x=F(x)
    assert 0 <= x < n
    total=term=F(1)
    for k in range(1,n+1):
        term*=x/k
        total+=term
    return total, total+(term*x/(n+1))/(1-x/(n+2))
def gtlog(y,x):
    return F(y)>exp_bounds(x)[1]
def ltlog(y,x):
    return F(y)<exp_bounds(x)[0]
d=2048
p=d-2
alpha=F(p,d)
assert gtlog(2,'.69') and ltlog(2,'.70') and ltlog(3,'1.1')
assert gtlog(F(3,2),'.405') and gtlog(F(8,7),'.125')
assert gtlog(F(5,4),'.2') and gtlog(F(13,10),'.26')
assert gtlog(F(10,9),'.10') and gtlog(F(4,3),'.28')
assert ltlog(40,4) and gtlog(3,F(d,d-2))
assert exp_bounds(1)[0]>F(9,4)
assert exp_bounds('.1')[1]<F('1.2')
assert 10*F('.31')**2<1 and F(5,16)**2*5>F('.69')**2
assert F(5,16)**2*6>F('.75')**2
assert F(9,4)**2+6*F(3,4)**2>8
assert max(comb(9,j)for j in range(10))==126
rho=F(127,128)
assert F(125,126)<rho
print('Sections 1-5: fixed inequalities checked')
b=2**d
G=3**d
eps=F(1,10**6)
assert b*100<G and 32*F('1.01')<40
assert F('3.03')*rho**p<eps
short=9*eps+(F(8,d)+4*eps)/F('.10')
assert short<F('.041') and F('.041')*F('1.1')<F('.046')
long=(F(4,d)+F('.046'))/F('.28')
assert long<F('.18') and F('.041')+F('.18')<F('.23')
def loss(j):
    first=(F(4,3)*F('.046') if j>=2 else 0)
    second=sum((1+F(i,3))*2*i*eps for i in range(2,j))
    return j*F('.23')/3+first+second+F(4,3)*sum(i*(F(4,d)+2*eps) for i in range(2,j+1))
bound=16*F('.23')/3+F(4,3)*F('.046')+6*240*eps+F(4,3)*135*(F(4,d)+2*eps)
assert loss(16)<=bound<F('1.66')
assert 1+F(16,3)-bound>F('4.03')
print('Sections 6-8: jump excluded, excess loss <=',bound)
assert F(2,d)*F(4,3)**p>F('9.09')
assert exp_bounds(4*alpha)[0]>F('9.09')*5 and alpha>F(1,5)
assert F(16,15)**p>F('9.09')
assert 5*d*F(6,7)**d<F('.1')
assert F('1.01')/(F(5,9)-F(40,d))<2
assert F(4,9)/F('.26')+F(10,45)<2
assert F('1.3')/(F(4,3)-F('1.3'))==39
assert 1-1/exp_bounds('.7')[0]>F('.7')**2
assert F(2,3)+F(10,d)<F('.68')
assert F(3,2)**d*(1-F(20,d))>1
assert F(4,3)-F('1.2')>F(4,40)
assert 4*F(3,4)**d*(2*d+14)<F(1,2)
for r in [F(3,4), F(6,7), F(2,3)]:
    assert (1+F(1,d))*r<1
for k in range(d,d+3):
    t=k//3
    assert 4*F(3,4)**k*(14+50*t*F(3,2)**t)<F(1,2)
    assert 250*F(2,3)**t<F('.1')
    assert 400*k*F(9,8)**k*F(2,3)**t<1
    assert (1+F(1,t))*F(3,4)**3*F(3,2)<1
    assert (1+F(3,k))*F(9,8)**3*F(2,3)<1
    print('Sections 9-11: d mod 3 =',k%3,'checked at',k,'tail ratios < 1')
assert 5*b<G and (224+16*d)*F(3,4)**d<1
assert F('.69')**2/2>F(1,5) and 2*b>10*d
assert 3**5<2**8 and 3**3>2**4 # log2 3 < 1.6 and > 4/3
assert F('.4')/(1-F('.4')/d)<F('.405')
for L,h,z in product([0,b-1],range(2),[0,b-1,2*b-2]):
    K=L+G-(b-1)*h+z
    if K>=G+b-1: continue
    assert K in [G-b+1,G]
    if K==G-b+1:assert (L,h,z)==(0,1,0)
print('Sections 12-14: small residual volumes and equality cases checked')

def constructions(n):
    # Cells of side 1/6 give common coordinates for the three examples.
    # Assert the volume and pairwise interior disjointness via cell ownership.
    thirds=[(tuple(2*i for i in c),2)for c in product(range(3),repeat=n)]
    merged=[((0,)*n,4)]+[(x,s)for x,s in thirds if max(x)>=4]
    refined=thirds[1:]+[(c,1)for c in product(range(2),repeat=n)]
    for tiles,K in zip([merged,thirds,refined],[3**n-2**n+1,3**n,3**n+2**n-1]):
        taken=set()
        assert len(tiles)==K
        for x,s in tiles:
            for cell in product(*(range(i,i+s)for i in x)):
                assert min(cell)>=0 and max(cell)<6 and cell not in taken
                taken.add(cell)
        assert len(taken)==6**n
for k in range(2,7):constructions(k)
for k in range(2,4097):
    modulus=2**k-1
    assert pow(3,k,modulus)!=2%modulus
    if k%2:
        assert modulus%12==7
    else:
        assert modulus%3==0
print('Cell controls 2..6 and congruence controls 2..4096 passed')
print('Endpoint checks complete. No claim of formal verification.')

primes=[p for p in range(5,190) if all(p%j for j in range(2,p))]
for p in primes:
    for n in [p-1,p*(p-1),p*p*(p-1)]:
        w=n;mod=p
        while w%p==0:w//=p;mod*=p
        for x in range(1,2*p+1):
            assert pow(x,n,mod)==int(x%p!=0)
        for num in [2,3]:
            k=num**n
            assert (k-1)%mod==0
print('Section 15: numerator congruence controls passed')
