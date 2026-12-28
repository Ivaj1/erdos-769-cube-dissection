from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import combinations_with_replacement
from math import ceil
W={}; stocks={}
for j,l in enumerate(open("fullnet.txt"),1):
    q,*s=map(int,l.split())
    c=Counter(F(t,2*q) for t in s)
    stocks[j]=c;W[j]=sum(F(v,2*s)for s,v in c.items())
W[18]=F(47);stocks[18]=Counter()
def patterns(d):
    out=[]
    def gen(start,cnt,cap,t):
        if not cnt:
            hits=sum((stocks[x]for x in t),Counter())
            lower=Counter({s:ceil(y/ceil(s*d))for s,y in hits.items()})
            if sum(s**3*v for s,v in lower.items())>F(1,4):return
            out.append((t,lower))
            return
        for j in range(start,19):
            if W[j]+8*(cnt-1)<=cap:gen(j,cnt-1,cap-W[j],t+(j,))
    gen(1,d,F(d*41,2),())
    return out
if __name__=="__main__":
 for d in [2,4,6]:
    p=patterns(d)
    print(d,len(p))
    if d==4:
        for t,h in p:print(t," ".join(str(k)+"^"+str(x) for k,x in h.items()))
