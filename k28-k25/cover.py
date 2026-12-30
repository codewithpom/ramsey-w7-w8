# coverage check: for a colouring with one bad pair, seen from every point with 12 red lines outside that pair, its neighbourhood graph must be
# in the list and its offsets among the choices of cube.py. The colouring is near-miss-1.txt (231 digits, column order, 1 = blue).
import subprocess
from nbs import graphs
from cube import offsets,autos
b=open('near-miss-1.txt').read().strip();n=22;A=[[0]*n for _ in range(n)];k=0
for j in range(n):
    for i in range(j): A[i][j]=A[j][i]=1-int(b[k]);k+=1
r=[sum(a) for a in A];com=lambda u,v,c:sum(A[u][w]==c==A[v][w] for w in range(n) if w not in(u,v))
bad={x for u in range(n) for v in range(u) if com(u,v,1)>7 or com(u,v,0)>4 for x in (u,v)};print('bad pair',bad,'degrees',sorted(r))
def g6(K): return chr(72)+''.join(chr(63+sum(z<<(5-q) for q,z in enumerate(t))) for t in [[K[i]>>j&1 for j in range(9) for i in range(j)][a:a+6] for a in range(0,36,6)])
G=graphs();can=lambda L:subprocess.run(['nauty-labelg','-q'],input='\n'.join(L)+'\n',capture_output=True,text=True).stdout.split()
S=set(can([l for l,_ in G]));assert len(S)==len(G);ok=0
for v in range(n):
    if r[v]!=12 or v in bad: continue
    B=[w for w in range(n) if w!=v and not A[v][w]];K=[sum(1<<j for j in range(9) if j!=i and not A[B[i]][B[j]]) for i in range(9)];x=[r[w]-12 for w in B]
    if bad<=set(B): continue            # the bad pair would sit inside K
    assert can([g6(K)])[0] in S;assert max(tuple(x[p[i]] for i in range(9)) for p in autos(K)) in offsets(K);ok+=1
print('covered from',ok,'points')
