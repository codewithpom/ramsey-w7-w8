"""Write certificates. python produce.py LISTS OUTDIR CADICAL r,i,j [r,i,j ...]
For each pair: r_i_j.cert (wheels and ordering clauses, see README) and r_i_j.lrat (proof by the CaDiCaL program on that fixed list).
Nothing here has to be trusted: verify.py checks the output. A pair that is not proved gets no .cert file, only a line on stdout."""
import sys,os,time,random,subprocess
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pysat.solvers import Solver
from link import cycles
LIMIT=3000
def load(f): return [list(map(int,l.split())) for l in open(f)]
def twins(g):
    left=set(range(len(g)));out=[]
    while left:
        a=min(left);c=[a]+[x for x in sorted(left) if x!=a and g[a]&~(1<<x)==g[x]&~(1<<a)]
        out+=zip(c,c[1:]);left-=set(c)
    return out
def find(R,B,limit):
    """collect clauses until the solver says False. Returns answer, ordering blocks, wheels"""
    r,b=len(R),len(B);n=1+r+b;k=r*b;rnd=random.Random(0);t=time.time()
    V=[[0]*n for _ in range(n)];C=[[None]*n for _ in range(n)]
    for i in range(1,n): C[0][i]=C[i][0]=int(i>r)
    for i in range(r):
        for j in range(b): V[1+i][1+r+j]=V[1+r+j][1+i]=i*b+j+1
    for g,o,flip in ((R,1,1),(B,1+r,0)):
        for i in range(len(g)):
            for j in range(len(g)):
                if i!=j: C[o+i][o+j]=(g[i]>>j&1)^flip
    s=Solver('cadical153');top=k;orders=[];wheels=[];seen=set()
    for x in range(1,k+1): s.add_clause([x,-x])
    for side,g in (('R',R),('B',B)):
        for x,y in twins(g):
            p,q=([[V[1+a][1+r+j] for j in range(b)] for a in (x,y)] if side=='R' else [[V[1+i][1+r+a] for i in range(r)] for a in (x,y)])
            e=None;cl=[]
            for u,v in zip(p,q):
                pre=[] if e is None else [-e];top+=1;cl+=[pre+[-u,v],pre+[u,v,top],pre+[-u,-v,top]];e=top
            orders.append((side,x,y,cl))
            for c in cl: s.add_clause(c)
    while time.time()-t<limit:
        q=s.solve()
        if q is False: s.delete();return 'impossible',orders,wheels
        if q is not True: s.delete();return 'error',None,None
        mod=set(x for x in s.get_model() if 0<x<=k)
        A=[[None if i==j else int(V[i][j] in mod) if V[i][j] else C[i][j] for j in range(n)] for i in range(n)]
        ad=[[{y for y in range(n) if y!=x and A[x][y]==c} for x in range(n)] for c in (0,1)];f=0
        for col,L in ((0,6),(1,7)):
            for h in range(n):
                for p in cycles(ad[col],set(ad[col][h]),L,rnd,8):
                    f+=1;ed=[(p[i],p[i-1]) for i in range(L)]+[(h,x) for x in p]
                    c=tuple(sorted({-V[x][y] if col else V[x][y] for x,y in ed if V[x][y]}))
                    if c not in seen: seen.add(c);s.add_clause(c);wheels.append(('rb'[col],h,p[:],c))
        if not f: s.delete();return 'FOUND',None,None
    s.delete();return 'timeout',None,None
def write(base,name,R,B,cadical,limit=LIMIT):
    q,orders,wheels=find(R,B,limit)
    if q!='impossible': return q
    top=len(R)*len(B)+sum(len(o[3])//3 for o in orders);cl=[c for o in orders for c in o[3]]+[w[3] for w in wheels]
    with open(base+'.cnf','w') as f: f.write(f'p cnf {top} {len(cl)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in cl))
    # exit code 20 = unsatisfiable; anything else is not a proof
    try: z=subprocess.run([cadical,'-q','--unsat','--lrat=1',base+'.cnf',base+'.lrat'],stdout=subprocess.DEVNULL,timeout=limit).returncode
    except subprocess.TimeoutExpired: z='timeout'
    os.remove(base+'.cnf')
    if z!=20:
        if os.path.exists(base+'.lrat'): os.remove(base+'.lrat')
        return f'proof run: {z}'
    with open(base+'.cert','w') as f:
        f.write('pair '+name+'\n')
        for side,x,y,c in orders: f.write(f'order {side} {x} {y} : '+' 0 '.join(' '.join(map(str,d)) for d in c)+' 0\n')
        for col,h,p,c in wheels: f.write(f'wheel {col} {h} '+' '.join(map(str,p))+' : '+' '.join(map(str,c))+' 0\n')
        f.write(f'end {len(orders)} {len(wheels)}\n')
    return 'impossible'
if __name__=='__main__':
    lists,out,cadical=sys.argv[1:4];G={}
    for a in sys.argv[4:]:
        r,i,j=map(int,a.split(','))
        for f in (f'R{r}',f'B{19-r}'):
            if f not in G: G[f]=load(f'{lists}/{f}.txt')
        t=time.time();q=write(f'{out}/{r}_{i}_{j}',f'{r} {i} {j}',G[f'R{r}'][i],G[f'B{19-r}'][j],cadical)
        print(r,i,j,q,f'{time.time()-t:.2f}',flush=True)
