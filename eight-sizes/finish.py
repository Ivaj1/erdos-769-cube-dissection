from pathlib import Path
import struct,sys
from collections import Counter
def tuples(path):
    return list(struct.iter_unpack("<17H", Path(path).read_bytes()))
def main():
    rows=set()
    for j in range(3,19):
        L=tuples(f"maybe{j}.bin")
        print(j,len(L),Counter(x[0]for x in L))
        rows.update(L)
    print("unique",len(rows))
    Path("terminal.txt").write_text("".join(" ".join(map(str,x))+"\n" for x in sorted(rows)))
if __name__=="__main__":main()
