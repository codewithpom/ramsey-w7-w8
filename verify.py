# Independent cross-check: different symmetry-breaking code (none of the cube logic), different solvers.
import sys,time,itertools as it
from hunt import Search, wheels
from pysat.solvers import Solver
def run(n,f,brk,limit,name='cadical153'):
    S=Search(n,f,7);  # only used for the orbit numbering
    s=Solver(name);v=S.var;b=S.b;cl=[]
    if brk:   # weaker breaking: rotations only
        for j in range(1,b):
            x=[v[3*j+d,0] for d in range(3)];cl+= [[x[0],-x[1]],[x[1],-x[2]]]
    if brk>1: # inner colours sorted
        for j in range(b-1): cl.append([-v[3*j+1,3*j],v[3*j+4,3*j+3]])
    nb=len(cl)
    for c in cl: s.add_clause(c)
    t=time.time();seen=set()
    while time.time()-t<limit:
        if not s.solve(): return 'UNSAT',time.time()-t,cl,S,nb
        val=[0]*(S.k+1)
        for l in s.get_model():
            if 0<l<=S.k: val[l]=1
        A=[[0 if i==j else val[v[i,j]] for j in range(n)] for i in range(n)]
        W=wheels(n,A,S.rnd)
        if not W: return 'SAT',time.time()-t,cl,S,nb
        for c,h,cy in W:
            L=len(cy);assert L==6+c and len(set(cy+[h]))==L+1
            t_=tuple(sorted({(-1 if c else 1)*v[a,b_] for a,b_ in [(h,x) for x in cy]+[(cy[i],cy[i-1]) for i in range(L)]}))
            if t_ not in seen: seen.add(t_);cl.append(list(t_));s.add_clause(t_)
    return 'TIMEOUT',limit,cl,S,nb
if __name__=='__main__':
    r=run(20,2,2,250);print('n20 f2 inner-sort+rotation',r[0],round(r[1],1),len(r[2]),flush=True)
    if r[0]=='UNSAT':
        for nm in ('glucose4','minisat22','maplechrono'):
            t=time.time();s=Solver(nm,bootstrap_with=r[2]);print(nm,s.solve(),round(time.time()-t,1),flush=True)
