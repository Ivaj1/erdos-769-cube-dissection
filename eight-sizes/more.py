from pathlib import Path
from struct import iter_unpack
import subprocess,sys
from math import gcd
names=[5,6,7,10,11,12,13,16,17]
v=set()
for j in names:
    f=Path(f"nine/maybe{j}.bin")
    data=f.read_bytes()
    if len(data):
        final=subprocess.run(["./qs9",str(j),"500000","1400"],input=data,stdout=subprocess.PIPE,check=True)
        data=final.stdout
    Path(f"nine/checked{j}.bin").write_bytes(data)
    v.update(iter_unpack("<19H",data))
path=Path("nine/terminal.txt")
path.write_text("".join(" ".join(map(str,a))+"\n"for a in sorted(v)))
with open("nine/left.txt","w")as out,path.open()as inp,open("nine/old.log","w")as err:
    subprocess.run(["./old","nine/trail.txt"],stdin=inp,stdout=out,stderr=err,check=True)
print("Final nine-size profiles",len(v),"unresolved",len(Path("nine/left.txt").read_text().splitlines()))