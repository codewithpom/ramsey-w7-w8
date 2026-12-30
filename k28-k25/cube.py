"""Split one K by the offsets of its 9 points: x_u = 3 - d_u - s_u with blue slack s_u >= max(0,-1-x_u), total s <= 3, up to symmetries of K."""
import sys,json,time,itertools as it
from threading import Timer
from pysat.solvers import Solver
from nbs import graphs
from nbt import build
def autos(K):
    n=9;out=[]
    def go(p):
        i=len(p)
        if i==n: out.append(tuple(p));return
        for y in range(n):
            if y not in p and K[y].bit_count()==K[i].bit_count() and all((K[i]>>j&1)==(K[y]>>p[j]&1) for j in range(i)): go(p+[y])
    go([]);return out
def offsets(K):
    d=[z.bit_count() for z in K];O=[[x for x in (1,0,-1,-2) if 3-t-x>=max(0,-1-x)] for t in d];A=autos(K);S=set()
    for x in it.product(*O):
        if sum(3-a-b for a,b in zip(d,x))<=3 and x.count(1)<=7 and x.count(-2)<=1: S.add(max(tuple(x[p[i]] for i in range(9)) for p in A))
    return sorted(S)
def split(K,lim,name='glucose4',end=float('inf')):
    cl,top,V,(P,N,Z)=build(K);res=[]
    s=Solver(name,bootstrap_with=cl)
    for x in offsets(K):
        if time.time()>end: res.append((x,None,0));continue
        a=[]
        for u,v in enumerate(x,13): a+=[P[u] if v==1 else -P[u],N[u] if v<0 else -N[u],Z[u] if v==-2 else -Z[u]]
        t=time.time();tm=Timer(lim,lambda:s.interrupt());tm.start();r=s.solve_limited(assumptions=a,expect_interrupt=True);tm.cancel();s.clear_interrupt();res.append((x,r,round(time.time()-t,1)))
    return res
if __name__=='__main__':
    G=graphs();D=[r for r in json.load(open('/tmp/sw.json'))['rows']]
    pick=[r for r in D if r[2]=='undecided'] or D;r=pick[int(sys.argv[1])];K=dict(G)[r[1]]
    print(r[:4],'degrees',[z.bit_count() for z in K],'offset choices',len(offsets(K)),flush=True);R=split(K,120)
    for x in R: print(*x,flush=True)
    print('total',sum(x[2] for x in R))
