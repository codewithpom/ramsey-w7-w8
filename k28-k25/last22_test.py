# do the extra rules in last22.build mean what they say? Compare with a direct check on random complete colourings (pair limits and degrees switched off).
import sys,random,itertools as it
import last22 as L, second22 as s
from pysat.solvers import Solver
H=dict(s.neighbourhoods())
orig=s.formula
def bare(E,x,loose=0,counts=None,keep=None):       # only line variables and offset labels
    top=0;B={};
    for i,j in it.combinations(range(22),2):
        if j==21: B[i,j]=i<9
        elif j<9: B[i,j]=(i,j) in E
        else: top+=1;B[i,j]=top
    hi=[top+q+1 for q in range(12)];low=[top+13+q for q in range(12)];two=[top+25+q for q in range(12)];top+=36
    keep.update(hi=hi,low=low,two=two);return [[-top,top]],B
s.formula=bare;random.seed(1);B0={l:bare(H[l],None,keep={})[1] for l,_ in L.OPEN};agree=Counter=0;yes=0
def good2(C,off,only):
    return good(C,off,only)
def good(C,off,only):
    kinds=[]
    for u in range(21):
        if off[u]!=0: continue
        N=[w for w in range(22) if C[u][w]];lo=sum(off[w]<0 for w in N);h=sum(off[w]>0 for w in N)
        if -2 in [off[w] for w in N] or (lo,h) not in (((3,2),) if only else ((1,0),(3,2))): return False
        for w in N:
            if sum(C[u][v] and C[w][v] for v in range(22) if v not in (u,w))<3-off[w]: return False
    return True
neg=0
for trial in range(260):
    l,_=random.choice(L.OPEN);only=random.random()<.5
    # few points with offset 0, dense blue, and for half of the trials one such point gets exactly the right neighbours
    x=tuple(random.choice([1,-1]) for _ in range(9));R=[random.choice([1,-1,-1,-2]) for _ in range(12)];u=random.randrange(12);R[u]=0
    for q in range(12):
        if q!=u and random.random()<.1: R[q]=0
    off=list(x)+R+[0];C=[[0]*22 for _ in range(22)];A=[];dens=random.choice([.7,.9,.97])
    W=[w for w in range(21) if w!=9+u];random.shuffle(W);kind=(3,2) if only or random.random()<.5 else (1,0);pick=[w for w in W if off[w]==-1][:kind[0]]+[w for w in W if off[w]==1][:kind[1]]
    if random.random()<.25: pick=pick[1:]
    if random.random()<.15: pick+=[w for w in W if off[w]==-2][:1]
    for (i,j),z in B0[l].items():
        q=z if isinstance(z,bool) else ((i+j-(9+u)) in pick if 9+u in (i,j) else random.random()<dens);C[i][j]=C[j][i]=int(q)
        if not isinstance(z,bool): A.append([z if q else -z])
    cl,B=L.build(H[l],x,only=only)
    base=22*21//2-36-66+0
    n0=max(z for z in B.values() if not isinstance(z,bool))
    for q in range(12): A+=[[n0+q+1 if R[q]==1 else -(n0+q+1)],[n0+13+q if R[q]<0 else -(n0+13+q)],[n0+25+q if R[q]==-2 else -(n0+25+q)]]
    S=Solver('cadical153',bootstrap_with=cl+A);a=S.solve();S.delete();b=good2(C,off,only);assert a==b,(trial,a,b);yes+=a
print('extra rules agree with a direct check on 260 random colourings; accepted',yes)
