"""The two cases left open by run22.py. In a colouring that is still possible EVERY point with 12 red lines has one of these two neighbourhoods, because all others
are settled. Both have: no blue neighbour with offset -2; (minus ones, ones) among the blue neighbours = (1,0) or (3,2); and d_w = 3 - x_w for every
blue neighbour w, so a point with 12 red lines and a blue neighbour w have exactly 3 - x_w common blue neighbours. These rules are added for all points.
python last22.py SECONDS [SOLVER]"""
import sys,time,itertools as it
from threading import Timer
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
import second22 as s
OPEN=[('HCQb`rK',(0,0,0,0,0,0,0,0,-1)),('H?bBThY',(0,0,1,1,0,0,-1,-1,-1))]
def build(E,x,rules=True,only=None,counts=None):
    """only=True: every point with 12 red lines is of the (3,2) kind (used once the other kind is excluded)"""
    keep={};cl,B=s.formula(E,x,keep=keep,counts=counts);hi,low,two=keep['hi'],keep['low'],keep['two'];top=max(abs(l) for c in cl for l in c);T=top+1;top+=1;cl.append([T])
    lit=lambda z:T if z is True else -T if z is False else z
    b=lambda u,w:lit(B[min(u,w),max(u,w)])
    def H(w): return hi[w-9] if 9<=w<21 else lit(w<9 and x[w]==1)
    def L(w): return low[w-9] if 9<=w<21 else lit(w<9 and x[w]<0)
    def Z(w): return two[w-9] if 9<=w<21 else -T
    def AND(p,q):
        nonlocal top
        top+=1;cl.extend([[-top,p],[-top,q],[top,-p,-q]]);return top
    def atleast(A,k):
        nonlocal top
        c=CardEnc.atleast(A,k,top_id=top,encoding=EncType.totalizer);top=max(top,c.nv);cl.extend(c.clauses)
    if not rules: return cl,B
    for u in range(21):
        off=[H(u),L(u)]                                   # u has 12 red lines unless one of these is true
        W=[w for w in range(22) if w!=u];lo=[AND(b(u,w),L(w)) for w in W];h=[AND(b(u,w),H(w)) for w in W]
        for w in W: cl.append(off+[-b(u,w),-Z(w)])
        top+=1;y=top                                      # y: the (3,2) kind, otherwise the (1,0) kind
        if only: cl.append([y])
        for A,k0,k1 in ((lo,1,3),(h,0,2)):
            n=len(A);pad=[off[0]]*n+[off[1]]*n
            atleast(A+[y]*(k1-k0)*0+pad,k0) if k0 else None
            atleast(A+[-y]*k1+pad,k1)                      # y -> at least k1
            atleast([-a for a in A]+[y]*(k1-k0)+pad,n-k0)  # not y -> at most k0
            atleast([-a for a in A]+pad,n-k1)              # at most k1 always
        for w in W:
            com=[AND(b(u,v),b(w,v)) for v in range(22) if v not in (u,w)]
            atleast(com+[H(w),-L(w)]+[off[0]]*4+[off[1]]*4+[-b(u,w)]*4,4)
    return cl,B
def ask(cl,lim,name='glucose42'):
    q=Solver(name,bootstrap_with=cl);tm=Timer(lim,lambda:q.interrupt());t=time.time();tm.start();r=q.solve_limited(expect_interrupt=True);tm.cancel();m=q.get_model() if r else None;q.delete();return r,time.time()-t,m
if __name__=='__main__':
    H=dict(s.neighbourhoods());lim=float(sys.argv[1]);name=sys.argv[2] if len(sys.argv)>2 else 'glucose42';word={False:'impossible',True:'FOUND',None:'open'}
    for l,x in OPEN:
        d=[sum(u in p for p in H[l]) for u in range(9)];assert all(d[u]==3-x[u] for u in range(9)) and (x.count(-1),x.count(1)) in ((1,0),(3,2)) and -2 not in x
    (l1,x1),(l2,x2)=OPEN;cl,_=build(H[l1],x1);r,t,_=ask(cl,lim,name);print('1.',l1,word[r],f'{t:.0f}s',flush=True)
    if r is not False: sys.exit('stopped: the second step needs the first')
    # now every point with 12 red lines is of the (3,2) kind; lastcount.py leaves four offset patterns, given here by (ones, minus ones, minus twos) in R
    for c in ((4,3,0),(3,2,0),(3,4,0),(2,3,0)):
        cl,_=build(H[l2],x2,only=True,counts=c);r,t,_=ask(cl,lim,name);print('2.',l2,c,word[r],f'{t:.0f}s',flush=True)
