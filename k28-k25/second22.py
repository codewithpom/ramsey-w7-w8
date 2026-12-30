"""Second check for the 22-point problem, written separately from nbs.py/nbt.py/cube.py. Other solver (Glucose 4.2 in the full run, CaDiCaL 1.9.5 in the control), sequential counters, no slack rule,
own list of neighbourhoods, own offset cases, other point order and other ordering of interchangeable points.
Point 21 has 12 red lines; its blue neighbours are 0..8 with known blue graph K, its red neighbours are 9..20. Variable true = blue.
python second22.py control | sample SEED COUNT SECONDS"""
import sys,time,random,subprocess,itertools as it
from threading import Timer
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
def neighbourhoods():
    """blue graphs on 9 points that can sit around a point with 12 red lines (offsets -2..1; blue slack s_u = 3 - d_u - x_u >= max(0,-1-x_u), total at most 3)"""
    out=[]
    for l in subprocess.run(['nauty-geng','-q','9','0:18'],capture_output=True,text=True).stdout.split():
        v=[ord(c)-63 for c in l[1:]];e=[(i,j) for j in range(9) for i in range(j)];E={p for q,p in enumerate(e) if v[q//6]>>(5-q%6)&1}
        d=[sum(u in p for p in E) for u in range(9)]
        if max(d)>4: continue
        nb=[{x for p in E if u in p for x in p if x!=u} for u in range(9)]
        if any(len(nb[a]&nb[b])>3 for a,b in e): continue
        if cases(d): out.append((l,frozenset(E)))
    return out
def cases(d):
    """all offset vectors allowed for blue degrees d (no symmetry used)"""
    out=[]
    def go(u,x,left):
        if u==9:
            if x.count(1)<=7 and x.count(-2)<=1: out.append(tuple(x))
            return
        for y in (-2,-1,0,1):
            s=3-d[u]-y
            if s>=max(0,-1-y) and s<=left: go(u+1,x+[y],left-s)
    go(0,[],3);return out
def orbit_reps(E,X):
    d=[sum(u in p for p in E) for u in range(9)];G=[]
    def ext(p):
        u=len(p)
        if u==9: G.append(p);return
        for w in range(9):
            if w not in p and d[w]==d[u] and all(((v,u) in E)==((min(p[v],w),max(p[v],w)) in E) for v in range(u)): ext(p+[w])
    ext([]);seen=set();R=[]
    for x in X:
        if x in seen: continue
        R.append(x);seen|={tuple(x[g[u]] for u in range(9)) for g in G}
    return R
def formula(E,x,loose=0,counts=None,keep=None):
    """counts = (ones, minus ones, minus twos) among the 12 red neighbours, if they are fixed"""
    cl=[];top=0
    def var():
        nonlocal top;top+=1;return top
    B={}
    for i,j in it.combinations(range(22),2):
        B[i,j]=(j if False else None) if False else (i<9 if j==21 else ((i,j) in E if j<9 else var()))
    b=lambda i,j:B[min(i,j),max(i,j)]
    def both(p,q,want):                                       # p and q both have colour want (True = blue)
        L=[]
        for z in (p,q):
            if z is True or z is False:
                if z!=want: return None
            else: L.append(z if want else -z)
        if len(L)<2: return L[0] if L else True
        t=var();cl.append([-L[0],-L[1],t]);return t              # one direction is enough for upper limits
    def limit(L,k):
        nonlocal top
        k-=sum(t is True for t in L);L=[t for t in L if t is not None and t is not True]
        if k<0: cl.append([]);return
        if len(L)>k: c=CardEnc.atmost(L,k,top_id=top,encoding=EncType.seqcounter);top=max(top,c.nv);cl.extend(c.clauses)
    for u,v in it.combinations(range(22),2):
        W=[w for w in range(22) if w!=u and w!=v]
        limit([both(b(u,w),b(v,w),True) for w in W],4+loose);limit([both(b(u,w),b(v,w),False) for w in W],7)
    low=[];two=[];hi=[]
    for u in range(9,21): h,l,z=var(),var(),var();hi.append(h);low.append(l);two.append(z);cl+=[[-h,-l],[-z,l]]
    def equal(L,k):
        nonlocal top
        k-=sum(t is True for t in L);L=[t for t in L if t is not True and t is not False]
        c=CardEnc.equals(L,k,top_id=top,encoding=EncType.seqcounter);top=max(top,c.nv);cl.extend(c.clauses)
    for u in range(9): equal([b(u,w) for w in range(22) if w!=u],9-x[u])
    for q,u in enumerate(range(9,21)): equal([b(u,w) for w in range(22) if w!=u]+[-low[q],-two[q],hi[q]],11)   # blue degree 9 - x
    limit(hi,7-x.count(1));limit(two,1-x.count(-2));limit(low,10-sum(y<0 for y in x))
    if keep is not None: keep.update(hi=hi,low=low,two=two)
    if counts:
        for L,k in ((hi,counts[0]),(low,counts[1]+counts[2]),(two,counts[2])): equal(L,k)
    for u in range(9,20):                                      # red neighbours of 21 in decreasing order of their lines to 8,7,...,0
        eq=[]
        for w in range(8,-1,-1): p,q=b(w,u),b(w,u+1);t=var();cl+=[eq+[p,-q],eq+[p,q,t],eq+[-p,-q,t]];eq=[-t]
    return cl,B
def decide(E,x,lim,loose=0,extra=None,name='cadical195',counts=None):
    cl,B=formula(E,x,loose,counts)
    if [] in cl: return False
    if extra: cl+=extra(B)
    s=Solver(name,bootstrap_with=cl)
    if name.startswith('cad'): r=s.solve()
    else: tm=Timer(lim,lambda:s.interrupt());tm.start();r=s.solve_limited(expect_interrupt=True);tm.cancel()
    s.delete();return r
def control():
    s=open('near-miss-1.txt').read().strip();C=[[0]*22 for _ in range(22)];k=0
    for j in range(22):
        for i in range(j): C[i][j]=C[j][i]=int(s[k]);k+=1
    d=[sum(r) for r in C];ok=n=0
    for v in range(22):
        if d[v]!=9: continue
        B=[w for w in range(22) if C[v][w]];R=[w for w in range(22) if w!=v and not C[v][w]];R.sort(key=lambda w:[-C[w][u] for u in reversed(B)]);O=B+R+[v]
        E={(i,j) for i,j in it.combinations(range(9),2) if C[O[i]][O[j]]};x=tuple(9-d[w] for w in B)
        fix=lambda V:[[V[i,j] if C[O[i]][O[j]] else -V[i,j]] for i,j in it.combinations(range(22),2) if V[i,j] is not True and V[i,j] is not False]
        a=decide(E,x,60,1,fix);c=decide(E,x,60,0,fix);n+=1;ok+=a is True and c is False
    print('control: accepted when loosened and rejected otherwise from',ok,'of',n,'points');return ok==n
if __name__=='__main__':
    if sys.argv[1]=='control': sys.exit(not control())
    G=neighbourhoods();print('neighbourhoods',len(G),flush=True);random.seed(int(sys.argv[2]))
    for l,E in random.sample(G,int(sys.argv[3])):
        d=[sum(u in p for p in E) for u in range(9)];X=orbit_reps(E,cases(d));t=time.time();r=[decide(E,x,float(sys.argv[4]),name='glucose42') for x in X]
        print(l,len(X),'cases',{q:r.count(q) for q in set(r)},f'{time.time()-t:.0f}s',flush=True)
