import sys
from pathlib import Path
sys.path.insert(0,'base')
from plusplus import factors
for (m,f),t in sorted(factors().items()):print(m,f,t)
