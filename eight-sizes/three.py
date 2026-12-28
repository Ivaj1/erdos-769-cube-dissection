from pathlib import Path
import struct,sys,subprocess
from collections import Counter
def tuples(path):
    return list(struct.iter_unpack("<17H", Path(path).read_bytes()))
def main():
    rows=set()
    for j in range(3,19):
        src=Path(f"maybe{j}.bin")
        out=Path(f"checked{j}.bin")
        with src.open("rb") as a,out.open("wb") as b:
            subprocess.run(["./sim4",str(j),"350000","900"],stdin=a,stdout=b,check=True)
        L=tuples(out)
        print(j,len(L),Counter(x[0]for x in L))
        rows.update(L)
    print("unique",len(rows))
    Path("terminal.txt").write_text("".join(" ".join(map(str,x))+"\n" for x in sorted(rows)))
if __name__=="__main__":main()
