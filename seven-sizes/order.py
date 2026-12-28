from collections import Counter
import sys
n=Counter()
data=set()
for file in sys.argv[1:]:
    for row in open(file):
        t=tuple(map(int,row.split()))
        q=t[0]
        assert len(t)==15 and sum(t[2::2])==47 and sum(x**3*y for x,y in zip(t[1::2],t[2::2]))==q**3
        data.add(t)
print("distinct",len(data), file=sys.stderr)
for row in sorted(data):
    q=row[0]
    if row[1]*2==q and row[2]==7:
        n["seven halves"]+=1
        continue
    n["remaining"]+=1
    print(*row)
print(sorted(n.items()),file=sys.stderr)
