"""usage: python try_all.py FILE...   Try to build a colouring from every slack graph listed (output of gen / filt)."""
import sys
from build import build, read
seen=set();found=0
for f in sys.argv[1:]:
    for l in open(f):
        if l in seen: continue
        seen.add(l);r,A=build(read(l))
        if r is not False:
            found+=1;print('*** COLOURING',r,flush=True)
            if A: open('FOUND_22.txt','w').write('\n'.join(''.join('-' if i==j else ('0' if A[i][j] else '1') for j in range(22)) for i in range(22))+'\n')
print(f'CONNECTED: {len(seen)} listed graphs tried, {found} give a colouring')
