"""Independent rational enclosures and counterchecks for the written proof.
All endpoints below are inclusive bounds rounded OUTWARD. No transcendental calls.
"""
from fractions import Fraction as F
from math import comb, gcd
from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")

# log x = 2 atanh((x-1)/(x+1)). Reduce to [1,2] by powers of 2.
def reduced(x):
    assert 1 <= x <= 2
    u=(x-1)/(x+1)
    lo=2*sum(u**j/j for j in range(1,43,2))
    return lo, lo+2*u**43/(43*(1-u*u))

def log(x):
    x=F(x)
    m=0
    while x>2:
        x/=2
        m+=1
    return tuple(a+m*b for a,b in zip(reduced(x),reduced(F(2))))

def below(x): return log(x)[0]
def above(x): return log(x)[1]
d=2048
g=d-2
c=F(g,d)
u=2**d
w=3**d
assert 100*u < w and 2*u > 10*d
assert below(2)>F('0.69') and above(2)<F('0.70')
assert above(3)<F('1.1') and above(F(9,4))<1
assert below(F(8,7))>F(1,8) and 5*below(F(5,4))>1
assert 1 < F(d,d-2) < below(3) and above(40)<4
assert 10*31**2<100**2
for area in [5,6,7,8]:
    bound=F(area*25,256)
    assert bound > (F(69,100) if area==5 else F(3,4))**2
    assert 10 < area/bound < 11
    assert bound < F(127,128)**2
# The two quadratics are increasing to the right of their minima.
for x,k in [(F(3,4),6),(F(1),4)]:
    assert (1+k)*x>3 and (3-x)**2+k*x*x >= 8
assert max(comb(9,j)for j in range(10))==126
rho=F(127,128)
assert F(125,126)<rho and 9/rho**2<10
print('Plane estimates and integral lengths near 1 verified.')

# Derive the recurrence total without the rounded probability bounds in the text.
eps=F(303,100)*rho**g
assert eps < F(1,10**6)
short=9*eps+(F(8,d)+4*eps)/below(F(10,9))
neg=short*above(3)
long=(F(4,d)+neg)/below(F(4,3))
assert short<F('0.041') and neg<F('0.046') and long<F('0.18')
assert below(F(10,9))>F('.1') and below(F(4,3))>F('.28')
loss=0
for j in range(1,17):
    i=j-1
    neg_i=[0,neg][i] if i<2 else 2*i*eps
    pos_j=0 if j==1 else F(4*j,d)+2*j*eps
    loss+=(1+F(i,3))*neg_i+(short+long)/3+F(4,3)*pos_j
coarse=(16*F('.23')/3+F(4,3)*F('.046')+6*240*F(1,10**6)
        +F(4,3)*135*(F(4,d)+F(2,10**6)))
assert loss<=coarse<F('1.66') and 1+F(16,3)-F('1.66')>F('4.03')
print('16 steps, sum of losses below', F(1+int(loss*1000),1000))

assert F(2,d)*F(4,3)**g>F('9.09') and F(16,15)**g>F('9.09')
assert above(F('9.09')*5)<4*c and c>F(1,5)
assert F(2,d)*F(g,2)==c
assert 4*F('1.01')<5 and 5*d*F(6,7)**d<F('.1')
assert below(F(6,5))>F('.1')
assert F('1.01')/(F(5,9)-F(40,d))<2
assert F(4,9)/below(F('1.3'))+F(10,45)<2
assert F('1.3')/(F(4,3)-F('1.3'))==39
assert F(2,3)+F(10,d)<F('.68') and above(F(100,51))<F('.70')
assert 1-2*F(1,d)>0 and F(3,2)**d*(1-F(20,d))>=1
assert 4*F(3,4)**d*(2*d+14)<F(1,2)
assert F(4,3)-F('1.2')>F(4,40)
assert (224+16*d)*F(3,4)**d<1
assert (1+F(1,d))*max(F(6,7),F(3,4),F(2,3))<1
for k in range(d,d+3):
    t=k//3
    a=F(2,3)**t
    assert 2**k<=3**k*a and 250*a<F('.1')
    assert 4*F(3,4)**k*(14+50*t/a)<F(1,2)
    assert 400*k*F(9,8)**k*a<1
    assert F(t+1,t)*F(3,4)**3*F(3,2)<1
    assert F(k+3,k)*F(9,8)**3*F(2,3)<1
assert below(2)**2>F(2,5) and 3**3>2**4 and 3**5<2**8
assert F('.4')/(1-F('.4')/d)<F('.405')<below(F(3,2))
print('Scale, section, three residue classes and small residual bounds verified.')

# The first two nonbinary counts cannot be binary counts, either.
# For odd j inspect the square status via reciprocity, and check small instances
# directly without depending on reciprocity in the small range.
for j in range(2,513):
    M=2**j-1
    assert pow(3,j,M) not in (1,2)
    if j%2:
        assert M%12==7 and gcd(M,3)==1 and pow(2,(j+1)//2,M)**2%M==2
        if j<15: assert all(x*x%M!=3 for x in range(M))
    else:assert M%3==0
# Test composite moduli, p-adic exponents, and tile counts with multiplicity.
for p in (5,7,11,13,17,19,23):
    for j in (p-1,p*(p-1),p*p*(p-1),2*p*(p-1)):
        Q=next(2**t for t in range(10) if 2**t>2*p)
        assert gcd(p,Q)==1
        # Merge two disjoint blocks of p^j unit tiles on a Q-grid.
        K=Q**j-2*p**j+2
        modulus=p
        while j%modulus==0:modulus*=p
        assert (K-1-2)%modulus==0
        assert (K-1-1)%modulus!=0
# The bound for denominators needs minimality and p>=5. A superfluous
# p on a grid of halves, or actual halves or thirds, fails in dimension 40.
for q in [2,3]:
    assert q**40 < 11**19
# An odd numerator may occur on a dyadic grid. Binary sides imply
# the count congruence. The reverse inference need not force
# a binary dissection. Merge one 3-block on a 4-grid in d=2.
assert (4**2-3**2+1)%3==2
# Use a 5-grid for a nonbinary count congruent to 1 modulo 3.
assert 5**2%3==1
print('Congruence, repeated-numerator, minimal-grid and small-prime controls passed.')
