"""Point 0 has red neighbourhood R (given graph of red lines) and blue neighbourhood B (given graph of blue lines).
Only the r*b lines between R and B are unknown. True = blue. Decide whether they can be coloured with no red W7 and no blue W8."""
import sys,time,random
from pysat.solvers import Solver
from link import cycles
def load(f): return [list(map(int,l.split())) for l in open(f)]
def E(g): return sum(bin(x).count('1') for x in g)//2
def twins(g):
    # classes of points that can be swapped without changing the graph
    n=len(g);left=set(range(n));out=[]
    while left:
        a=min(left);c=[a]+[x for x in sorted(left) if x!=a and (g[a]&~(1<<x))==(g[x]&~(1<<a))]
        out.append(c);left-=set(c)
    return out
def glue(R,B,limit=60,seed=0,sym=True):
    r,b=len(R),len(B);n=1+r+b;rnd=random.Random(seed);C=[[None]*n for _ in range(n)];V=[[0]*n for _ in range(n)];k=0
    for i in range(1,n): C[0][i]=C[i][0]=int(i>r)
    for i in range(r):
        for j in range(r):
            if i!=j: C[1+i][1+j]=1-(R[i]>>j&1)
    for i in range(b):
        for j in range(b):
            if i!=j: C[1+r+i][1+r+j]=B[i]>>j&1
    for i in range(r):
        for j in range(b): k+=1;V[1+i][1+r+j]=V[1+r+j][1+i]=k
    s=Solver('cadical153');t=time.time();seen=set();rounds=0
    for x in range(1,k+1): s.add_clause([x,-x])
    top=k
    def lex(p,q):            # row p <= row q (0 before 1), first difference decides
        nonlocal top
        e=None               # e true => all earlier entries equal
        for x,y in zip(p,q):
            pre=[] if e is None else [-e]
            s.add_clause(pre+[-x,y]);top+=1
            s.add_clause(pre+[x,y,top]);s.add_clause(pre+[-x,-y,top]);e=top
    if sym:
        for c in twins(R):
            for x,y in zip(c,c[1:]): lex([V[1+x][1+r+j] for j in range(b)],[V[1+y][1+r+j] for j in range(b)])
        for c in twins(B):
            for x,y in zip(c,c[1:]): lex([V[1+i][1+r+x] for i in range(r)],[V[1+i][1+r+y] for i in range(r)])
    def add(col,ed):
        c=[]
        for a,d in ed:
            if V[a][d]: c.append(-V[a][d] if col else V[a][d])
            elif C[a][d]!=col: raise AssertionError
        c=tuple(sorted(set(c)))
        if c not in seen: seen.add(c);s.add_clause(c)
    while time.time()-t<limit:
        q=s.solve();rounds+=1
        if q is False: return 'impossible',time.time()-t,rounds,None
        mod=set(x for x in s.get_model() if 0<x<=k);A=[[None if i==j else (int(V[i][j] in mod) if V[i][j] else C[i][j]) for j in range(n)] for i in range(n)]
        ad=[[set(y for y in range(n) if y!=x and A[x][y]==c) for x in range(n)] for c in (0,1)];f=0
        for col,L in ((0,6),(1,7)):
            for h in range(n):
                for p in cycles(ad[col],set(ad[col][h]),L,rnd,8): add(col,[(p[i],p[i-1]) for i in range(L)]+[(h,x) for x in p]);f+=1
        if not f: return 'FOUND',time.time()-t,rounds,A
    return 'timeout',time.time()-t,rounds,None
if __name__=='__main__':
    need={7:45,8:39,9:36,10:36,11:39};rnd=random.Random(5)
    for r in (11,7,10,9,8):
        R,B=load(f'lists/R{r}.txt'),load(f'lists/B{19-r}.txt');P=[(i,j) for i,x in enumerate(R) for j,y in enumerate(B) if E(x)+E(y)>=need[r]]
        for i,j in rnd.sample(P,min(5,len(P))):
            q,t,k,A=glue(R[i],B[j],20);print(r,19-r,'edges',E(R[i]),E(B[j]),q,f'{t:.1f}s rounds {k}',flush=True)
            if A: print('CANDIDATE',A,flush=True)
