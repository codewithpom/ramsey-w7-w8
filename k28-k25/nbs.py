"""One point v (12 red lines) with a given blue graph K on its 9 blue neighbours. Everything else is unknown, offsets included.
True = red. x_u = red degree - 12, coded by P (x=1), N (x<=-1), Z (x=-2). Uses only: every x is in -2..1, at most 7 points with x=1,
at most 10 with x<0, at most one with x=-2 (prof.py)."""
import sys,time,random,itertools as it,subprocess
from threading import Timer
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
def graphs():
    G=subprocess.run(['nauty-geng','-q','-D4','9','6:18'],capture_output=True,text=True).stdout.split();out=[]
    for l in G:
        d=[ord(c)-63 for c in l];bits=[(y>>(5-i))&1 for y in d[1:] for i in range(6)];K=[0]*9;k=0
        for j in range(9):
            for i in range(j):
                if bits[k]: K[i]|=1<<j;K[j]|=1<<i
                k+=1
        # cheapest slack: x_u = min(1, 3-d_u), s_u = 3-d_u-x_u ; total blue slack at v is at most 3
        dg=[z.bit_count() for z in K]
        if sum(max(0,2-t) for t in dg)>3 or sum(t==0 for t in dg)>1: continue
        if sum(t<=2 for t in dg)>10: continue
        if any((K[i]&K[j]).bit_count()>3 for i in range(9) for j in range(i)): continue
        out.append((l,K))
    return out
def build(K,tol=0,lex=True):
    n=22;V={};top=1;cl=[[1]];T=1
    def new():
        nonlocal top;top+=1;return top
    for i,j in it.combinations(range(n),2):
        V[i,j]=(T if j<=12 else -T) if i==0 else ((-T if K[i-13]>>(j-13)&1 else T) if i>=13 else new())
    e=lambda i,j:V[min(i,j),max(i,j)]
    P=[new() for _ in range(n)];N=[new() for _ in range(n)];Z=[new() for _ in range(n)]
    for u in range(n): cl+=[[-P[u],-N[u]],[-Z[u],N[u]]]
    cl+=[[-P[0]],[-N[0]]]
    def andv(a,b):
        if -T in(a,b) or a==-b: return -T
        if a==T: return b
        if b==T: return a
        z=new();cl.extend([[-z,a],[-z,b],[z,-a,-b]]);return z
    def card(L,lo,hi):
        nonlocal top
        k=sum(l==T for l in L);L=[l for l in L if abs(l)!=T];lo=max(0,lo-k);hi-=k
        if hi<0 or lo>len(L): cl.append([]);return
        if hi<len(L):
            c=CardEnc.atmost(L,hi,top_id=top,encoding=EncType.totalizer);top=max(top,c.nv);cl.extend(c.clauses)
        if lo>0:
            c=CardEnc.atleast(L,lo,top_id=top,encoding=EncType.totalizer);top=max(top,c.nv);cl.extend(c.clauses)
    card(P,0,7);card(N,0,10);card(Z,0,1)
    for u in range(n): card([e(u,w) for w in range(n) if w!=u]+[N[u],Z[u],-P[u]],13,13)
    for u,v in it.combinations(range(n),2):
        red=[andv(e(u,w),e(v,w)) for w in range(n) if w not in(u,v)];E=e(u,v)
        card(red,0,7)                                                               # red common <= 7
        card(red+[E,E,-P[u],-P[v],N[u],N[v],Z[u],Z[v]],0,10+tol)                    # blue common <= 4
        for a,b in ((u,v),(v,u)): card(red+[E,N[a],N[a],N[b],Z[a],Z[b],P[a]],4-tol,99)  # slack budget
    if lex:
        for i in range(1,12):
            same=None
            for w in range(13,22):
                a,b=e(i,w),e(i+1,w);c=[] if same is None else [-same];cl.append(c+[-a,b]);z=new();cl+=[c+[a,b,z],c+[-a,-b,z]];same=z
    return cl,top,V,(P,N,Z)
def run(K,lim,tol=0,extra=(),name='glucose4'):
    cl,top,V,_=build(K,tol);cl+=[list(x) for x in extra(V)] if extra else [];s=Solver(name,bootstrap_with=cl);t=time.time()
    tm=Timer(lim,lambda:s.interrupt());tm.start();r=s.solve_limited(expect_interrupt=True);tm.cancel()
    m=s.get_model() if r else None;c=s.accum_stats()['conflicts'];s.delete();return r,time.time()-t,c,m,V
if __name__=='__main__':
    G=graphs();print('neighbourhood graphs K to test:',len(G),flush=True);random.seed(3)
    for l,K in random.sample(G,int(sys.argv[2])):
        r,t,c,_,_=run(K,float(sys.argv[1]));print(sorted(z.bit_count() for z in K),r,f'{t:.1f}s',c,flush=True)
