"""Check all three public scheduler files against revision 692a343."""
from hashlib import sha1
from pathlib import Path
blobs={"qs9.cpp":"42f0e62f8c38d7f63810f3251c03af147bc489ec","sim4.cpp":"4f4188ebcd0a38af28e67203235a286a5f5a4fd4","controls_sim.cpp":"3b4fd490c3a496e9034ae4cc9b54010cdde9000c"}
for name,h in blobs.items():
    b=Path("official",name).read_bytes()
    true=sha1(b"blob "+str(len(b)).encode()+b"\x00"+b).hexdigest()
    print(name,true)
    assert h==true
    assert b==Path("base",name).read_bytes()
