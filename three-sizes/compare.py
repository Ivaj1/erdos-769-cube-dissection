#!/usr/bin/env python3
"""Compare plain-text and JSON outputs without importing either checker."""
import json
import re
import sys
from pathlib import Path
from collections import Counter
from itertools import product


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def key(p):
    q,s,n=p
    return (q,*s,*n)


def check_certificate(obj):
    q,s,n=obj["profile"]
    require(len(n)==len(s) and 1<=len(s)<=3,"arity")
    require(sorted(set(s),reverse=True)==s and min(s)>0,"side order")
    require(Counter(t[0] for t in obj["tiles"])==dict(zip(s,n)), "histogram")
    cells=Counter()
    for a,p in obj["tiles"]:
        require(len(p)==3 and all(isinstance(i,int) and 0<=i<=q-a for i in p),"outside")
        cells.update(product(*(range(x,x+a) for x in p)))
    require(len(cells)==q**3 and set(cells.values())=={1},"missing/repeated cell")


def main():
    if len(sys.argv)!=4:
        raise SystemExit("Usage: python3 compare.py results.json lean.log short47.log")
    data,lean,short=[Path(p).read_text(encoding="utf8") for p in sys.argv[1:]]
    data=json.loads(data)
    decoder=json.JSONDecoder()
    raw=[]
    for _ in range(5):
        lean=lean.lstrip()
        field,end=decoder.raw_decode(lean)
        raw.append(field)
        lean=lean[end:]
    e_count,rows,e_len,final,totals=raw
    direct=[]
    for line in short.splitlines():
        if re.fullmatch(r"[0-9]+ \([0-9, ]+\) \([0-9, ]+\)",line):
            direct.append(tuple(map(int,re.findall(r"[0-9]+",line))))
    require(len(direct)==9 and sorted(direct)==sorted(map(tuple,rows)),"47-only mismatch")
    require(e_count==203 and e_len==len(final)==25,"Lean counts")
    require(sorted(map(tuple,final))==sorted(map(key,data["F"])),"different final profiles")
    require(set(direct).issubset(set(map(key,data["D"]))),"E47 outside D")
    require(totals==data["spectrum"],"different totals")
    certs=data["certificates"]
    for obj in certs:
        check_certificate(obj)
    require(len(set(key(c["profile"]) for c in certs))==len(certs)==40,"nonunique certificates")
    require({sum(c["profile"][2]) for c in certs}==set(totals),"certificate spectrum")
    require({key(c["profile"]) for c in certs if len(c["profile"][1])==3}
            ==set(map(tuple,final)),"missing three-size witnesses")
    print("Lean and short47 agree on all nine profiles.")
    print("Lean and audit agree on all 25 surviving three-size profiles and all totals.")
    print("All 40 coordinate certificates exactly cover each integer cell once.")


if __name__=="__main__":
    main()
