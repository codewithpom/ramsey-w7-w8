"""Second check, written separately from glue.py: other solver (Glucose 4), own wheel finder on bitmasks, own variable layout,
own choice of pairs, and interchangeable points ordered the other way round (columns first, larger first).
python second.py SHARD SHARDS OUT          python second.py control"""
import sys,json,time
from fractions import Fraction
from multiprocessing import Pool
from pysat.solvers import Glucose4
def read(f): return [tuple(int(x) for x in l.split()) for l in open(f)]
def lines(g): return sum(x.bit_count() for x in g)//2
def ring(ad,S,L,skip):
    """a ring of length L inside point set S (bitmask) or None"""
    order=[i for i in range(len(ad)) if S>>i&1];order=order[skip%max(1,len(order)):]+order[:skip%max(1,len(order))]
    for s in order:
        path=[s]
        def go(x,free):
            if len(path)==L: return ad[x]>>s&1
            m=ad[x]&free
            while m:
                y=m.bit_length()-1;m^=1<<y;path.append(y)
                if go(y,free&~(1<<y)): return True
                path.pop()
            return False
        if go(s,S&~(1<<s)): return path
        S&=~(1<<s)
    return None
def solve(R,B,limit=1500):
    r,b=len(R),len(B);N=r+b+1;hub=N-1             # red side 0..r-1, blue side r..r+b-1, hub last
    var={};red=[0]*N;blue=[0]*N
    def put(m,x,y): m[x]|=1<<y;m[y]|=1<<x
    for i in range(r):
        put(red,hub,i)
        for j in range(i): put(red if R[i]>>j&1 else blue,i,j)
    for i in range(b):
        put(blue,hub,r+i)
        for j in range(i): put(blue if B[i]>>j&1 else red,r+i,r+j)
    for j in range(b):
        for i in range(r): var[i,r+j]=len(var)+1     # true = red here
    S=Glucose4();nv=len(var);aux=nv
    def geq(p,q):                                    # p >= q as 0/1 words
        nonlocal aux
        same=None
        for x,y in zip(p,q):
            c=[] if same is None else [-same]
            S.add_clause(c+[x,-y]);aux+=1;S.add_clause(c+[x,y,aux]);S.add_clause(c+[-x,-y,aux]);same=aux
    def swap(g,i,j): return g[i]&~(1<<j)==g[j]&~(1<<i)
    for g,line in ((R,lambda i:[var[i,r+j] for j in range(b)]),(B,lambda j:[var[i,r+j] for i in range(r)])):
        for i in range(len(g)):
            for j in range(i+1,len(g)):
                if swap(g,i,j): geq(line(i),line(j));break
    t=time.time();turn=0
    while time.time()-t<limit:
        a=S.solve()
        if a is False: S.delete();return 'impossible',None
        if a is not True: S.delete();return 'error',None
        T=S.get_model();rd,bl=red[:],blue[:]
        for (x,y),v in var.items(): put(rd if v<=len(T) and T[v-1]>0 else bl,x,y)
        bad=0;turn+=1
        for ad,L,sg in ((rd,6,-1),(bl,7,1)):
            for h in range(N):
                for k in range(3):
                    p=ring(ad,ad[h],L,turn+5*k)
                    if p is None: break
                    e=[(p[i],p[i-1]) for i in range(L)]+[(h,x) for x in p];assert len(set(p))==L and h not in p and all(ad[x]>>y&1 for x,y in e)
                    c={sg*var[min(q),max(q)] for q in e if (min(q),max(q)) in var};S.add_clause(list(c));bad+=1
        if not bad: S.delete();return 'FOUND',[rd[x] for x in range(N)]
    S.delete();return 'timeout',None
def pairs(m,n):
    c=0
    for r in range(7,12):
        b=19-r;need=171-Fraction(3*r*b,2);BB=[(j,g,lines(g)) for j,g in enumerate(read(f'lists/B{b}.txt'))]
        for i,g in enumerate(read(f'lists/R{r}.txt')):
            for j,h,e in BB:
                if lines(g)+e>=need:
                    if c%n==m: yield r,i,j,g,h
                    c+=1
def job(p): t=time.time();q,A=solve(p[3],p[4]);return p[0],p[1],p[2],q,time.time()-t,A
if __name__=='__main__':
    if sys.argv[1]=='control':
        W=[[int(c)if c in '01' else 0 for c in l.strip()] for l in open('../witness19.txt') if l[0] in '-01'];n=len(W);ok=0
        for v in range(n):
            P=[x for x in range(n) if x!=v and W[v][x]==0];Q=[x for x in range(n) if x!=v and W[v][x]==1]
            f=lambda P,c:[sum(1<<j for j,y in enumerate(P) if y!=x and W[x][y]==c) for x in P];ok+=solve(f(P,0),f(Q,1))[0]=='FOUND'
        print('control: rebuilt from',ok,'of',n,'points');sys.exit(ok!=n)
    m,n=int(sys.argv[1]),int(sys.argv[2]);D={'shard':m,'shards':n,'given':0,'impossible':{},'other':[],'slowest':0}
    with Pool() as pool:
        for r,i,j,q,t,A in pool.imap_unordered(job,pairs(m,n),8):
            D['given']+=1;D['slowest']=max(D['slowest'],round(t,1))
            if q=='impossible': D['impossible'][str(r)]=D['impossible'].get(str(r),0)+1
            else: D['other'].append([r,i,j,q,A]);print(r,i,j,q,flush=True)
    json.dump(D,open(sys.argv[3],'w'));print(D['given'],D['impossible'],'other',len(D['other']))
