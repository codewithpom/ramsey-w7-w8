"""Stronger version of nbs.py: the slack g of every pair is written in unary and the slack rule (row sum 3 + x^2) is given to the solver."""
import sys,time,random,itertools as it
from threading import Timer
from pysat.solvers import Solver
from nbs import graphs
def build(K,tol=0,lex=True,rows=True):
    n=22;V={};top=1;cl=[[1]];T=1
    def new():
        nonlocal top;top+=1;return top
    def andv(a,b):
        if -T in(a,b) or a==-b: return -T
        if a==T or a==b: return b
        if b==T: return a
        z=new();cl.extend([[-z,a],[-z,b],[z,-a,-b]]);return z
    def merge(a,b,cap):             # unary sorted counts, both directions, values above cap are cut to cap
        if not a: return b
        if not b: return a
        m=min(len(a)+len(b),cap);o=[new() for _ in range(m)]
        for i in range(len(a)+1):
            for j in range(len(b)+1):
                if i+j>0: cl.append(([-a[i-1]] if i else [])+([-b[j-1]] if j else [])+[o[min(i+j,m)-1]])
                if i+j<m: cl.append(([a[i]] if i<len(a) else [])+([b[j]] if j<len(b) else [])+[-o[i+j]])
        return o
    def unary(L,cap):
        L=[[l] for l in L if l!=-T]
        if not L: return []
        while len(L)>1: L=[merge(L[i],L[i+1],cap) if i+1<len(L) else L[i] for i in range(0,len(L),2)]
        return L[0]
    def atmost(L,k):
        o=unary(L,k+1)
        if len(o)>k: cl.append([-o[k]])
    def exactly(L,k):
        o=unary(L,k+1)
        if len(o)>k: cl.append([-o[k]])
        cl.append([o[k-1]] if len(o)>=k else [])
    for i,j in it.combinations(range(n),2):
        V[i,j]=(T if j<=12 else -T) if i==0 else ((-T if K[i-13]>>(j-13)&1 else T) if i>=13 else new())
    e=lambda i,j:V[min(i,j),max(i,j)]
    P=[new() for _ in range(n)];N=[new() for _ in range(n)];Z=[new() for _ in range(n)]
    for u in range(n): cl+=[[-P[u],-N[u]],[-Z[u],N[u]]]
    P[0]=N[0]=Z[0]=-T
    atmost(P,7);atmost(N,10);atmost(Z,1)
    neg=lambda l:-l
    for u in range(n): exactly([e(u,w) for w in range(n) if w!=u]+[N[u],Z[u],-P[u]],13)
    G={u:[] for u in range(n)}
    for u,v in it.combinations(range(n),2):
        red=unary([andv(e(u,w),e(v,w)) for w in range(n) if w not in(u,v)],10);E=e(u,v)
        if len(red)>7: cl.append([-red[7]])
        ex=unary([E]+[andv(E,q) for q in (N[u],Z[u],N[v],Z[v])]+[-andv(E,P[u]),-andv(E,P[v])],10)
        S=merge(red,ex,10)                                  # S = 9 - g
        if len(S)>9+tol: cl.append([-S[9+tol]])
        if rows:
            g=[-S[k] if k<len(S) else T for k in range(2,9)]  # one bit for each unit of slack (at most 7)
            G[u]+=g;G[v]+=g
            for k in range(2): cl.append([S[k]] if len(S)>k else [])
    if rows:
        for u in range(n): atmost(G[u]+[-P[u],-N[u]]+[-Z[u]]*3,8+tol)
    if lex:
        for i in range(1,12):
            same=None
            for w in range(13,22):
                a,b=e(i,w),e(i+1,w);c=[] if same is None else [-same];cl.append(c+[-a,b]);z=new();cl+=[c+[a,b,z],c+[-a,-b,z]];same=z
    return cl,top,V,(P,N,Z)
def run(K,lim,name='glucose4',rows=True):
    cl,top,V,_=build(K,rows=rows);s=Solver(name,bootstrap_with=cl);t=time.time();tm=Timer(lim,lambda:s.interrupt());tm.start();r=s.solve_limited(expect_interrupt=True);tm.cancel()
    m=s.get_model() if r else None;c=s.accum_stats()['conflicts'];s.delete();return r,time.time()-t,c,m,len(cl)
if __name__=='__main__':
    G=graphs();random.seed(3);S=random.sample(G,7);rows=sys.argv[1]=='1'
    for i in map(int,sys.argv[2:]):
        r,t,c,_,k=run(S[i][1],130,rows=rows);print('rows',rows,i,r,f'{t:.0f}s conflicts {c} clauses {k}',flush=True)
