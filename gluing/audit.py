# tests of the counting argument and of the lists
import random,itertools as it,subprocess,shutil
from fractions import Fraction as F
W=[[int(c) if c in '01' else 0 for c in l.strip()] for l in open('../witness19.txt') if l[0] in '-01']
def side(C,v,c): return [x for x in range(len(C)) if x!=v and C[v][x]==c]
def inner(C,P,c): return sum(C[x][y]==c for x,y in it.combinations(P,2))
for q in range(300):
    p=random.random();C=[[0]*20 for _ in range(20)]
    for i,j in it.combinations(range(20),2): C[i][j]=C[j][i]=int(random.random()<p)
    s=0
    for v in range(20): P,Q=side(C,v,0),side(C,v,1);s+=inner(C,P,0)+inner(C,Q,1)-(171-F(3*len(P)*len(Q),2))
    assert s==0
print('counting identity holds on 300 random 20-point colourings')
def g6(a):
    n=len(a);b=[a[i]>>j&1 for j in range(n) for i in range(j)];b+=[0]*(-len(b)%6);return chr(63+n)+''.join(chr(63+sum(b[i+q]<<(5-q) for q in range(6))) for i in range(0,len(b),6))
def canon(L): return subprocess.run([shutil.which('nauty-labelg') or 'labelg','-q'],input='\n'.join(map(g6,L))+'\n',capture_output=True,text=True).stdout.split()
lowR={7:9,8:9,9:11,10:15,11:21};lowB={12:32,11:23,10:16,9:15,8:16};hit=0
for k,c,low in (('R',0,lowR),('B',1,lowB)):
    S={n:canon([list(map(int,l.split())) for l in open(f'lists/{k}{n}.txt')]) for n in low}
    for n in S: assert len(set(S[n]))==len(S[n])
    for v in range(19):
        P=side(W,v,c)
        if len(P) in low and inner(W,P,c)>=low[len(P)]:
            g=[sum(1<<j for j,y in enumerate(P) if y!=x and W[x][y]==c) for x in P];assert canon([g])[0] in S[len(P)];hit+=1
print('neighbourhoods of the 19-point colouring found in the lists:',hit,'and none missing; no list has repeats')
exR={5:10,6:11,7:13,8:16,9:20,10:21,11:23,12:26};exB={6:15,7:16,8:18,9:21,10:25,11:30,12:36,13:42,14:49}
for n in range(5): exR[n]=n*(n-1)//2
for n in range(6): exB[n]=n*(n-1)//2
for n in range(13,20): exR[n]=n*exR[n-1]//(n-2)
for n in range(15,20): exB[n]=n*exB[n-1]//(n-2)
print('red degrees that a crowded point can have:',[r for r in range(20) if exR[r]+exB[19-r]>=171-F(3*r*(19-r),2)])
