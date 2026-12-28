from itertools import islice
import sys, gzip
name, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with gzip.open(name,'rb') as g:
   g.seek(34*a)
   data = g.read(34*(b-a))
   assert len(data)==34*(b-a)
   sys.stdout.buffer.write(data)
