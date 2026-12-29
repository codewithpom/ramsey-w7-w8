"""Try to build a colouring from every disconnected slack graph that passed the square test."""
import sys,time
from build import build
def comp(n,i):
    with open(f'C{n}.bin','rb') as f: f.seek(3*n*i);k=f.read(3*n)
    N=[[0]*n for _ in range(n)]
    for q in range(0,3*n,2): N[k[q]][k[q+1]]+=1;N[k[q+1]][k[q]]+=1
    assert all(sum(r)==3 for r in N);return N
bad=0;t0=time.time();sh,of=(int(v) for v in sys.argv[1].split('/')) if len(sys.argv)>1 else (0,1);L=[l.split() for l in open('disc22.txt')][sh::of]
for w in L:
    N=[[0]*22 for _ in range(22)];o=0
    for x in w:
        n,i=map(int,x.split('#'));M=comp(n,i)
        for a in range(n):
            for b in range(n): N[o+a][o+b]=M[a][b]
        o+=n
    assert o==22
    r,A=build(N)
    if r is not False: bad+=1;print('***',w,r,A,flush=True)
print(f'Disconnected: {len(L)} graphs tried, {bad} give a colouring, {time.time()-t0:.0f}s')
