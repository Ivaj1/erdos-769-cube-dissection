#!/usr/bin/env python3
from collections import Counter
from itertools import product,combinations_with_replacement
from fractions import Fraction as F
import math
def lines(values):
    keys=sorted(values)
    for amounts in product(*(range(1+values[x]) for x in keys)):
        if sum(x*n for x,n in zip(keys,amounts))==1:
            yield Counter({x:n for x,n in zip(keys,amounts) if n})
def combine(row):
    q=math.lcm(*(x.denominator for x in row))
    return q,tuple((int(x*q),row[x]) for x in sorted(row,reverse=True))
def pack(v):
    return sum(sorted(v.elements(),reverse=True)[:2])<=1 and all(sum(v[t] for t in v if t>=a)<=(1//a)**3 for a in v)
def main():
    squares=[]
    for q,*x in (map(int,line.split()) for line in open("fullnet.txt")):
        squares.append(Counter(F(t,q) for t in x))
    charts=[list(lines(c)) for c in squares]
    out={}
    for i,j,k in combinations_with_replacement(range(len(squares)),3):
        A,B,C=squares[i],squares[j],squares[k]
        for x,y,z in product(charts[i],charts[j],charts[k]):
            if x not in charts[j] or y not in charts[k] or z not in charts[i]:continue
            for c in x&y&z:
                h=Counter([c])
                if not x+z<=A+h or not x+y<=B+h or not y+z<=C+h:continue
                v=A+B+C+h-x-y-z
                if not pack(v):continue
                q,t=combine(v)
                V=sum(n*a**3 for a,n in t)
                if V>=q**3:continue
                minold=min(a for a,n in t)
                def area(v):
                    return sum(x*x*n for x,n in v.items())
                amin=1
                for a,b,shared in [(i,j,x),(j,k,y),(k,i,z)]:
                    for L,R in product(charts[a],charts[b]):
                        for s in L&R&shared:
                            amin=min(amin,area(L)+area(R)-s*s)
                assert (amin*q*q).denominator==1
                if amin>=1:continue
                out[q,t]=min(out.get((q,t),q*q),int(amin*q*q))
    for (q,t),cross in sorted(out.items(),key=lambda z:(len(z[0][1]),z)):
        print(q,cross,*(a for pair in t for a in pair))
if __name__=="__main__":main()
