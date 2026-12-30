"""Second-moment test. Group points by offset. n[i,d] = number of points of class i having d_j red neighbours in class j.
Linear facts: class sizes; red lines between classes agree; for every pair of classes, the number of (centre, pair) red 2-paths
equals the sum of common-neighbour counts = caps - slack; slack per class = k(3+x^2); parity of red slack per point."""
import sys,itertools as it,numpy as np
from collections import Counter
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
P=[tuple(map(int,l.split())) for l in open('pats2.txt')]
def test(p,tl=60):
    cl=sorted(Counter(p).items());m=len(cl);X=[a for a,_ in cl];K=[k for _,k in cl];cols=[]
    for i in range(m):
        cap=[K[j]-(i==j) for j in range(m)]
        for d in it.product(*(range(c+1) for c in cap)):
            if sum(d)!=12+X[i]: continue
            rmin=sum(d[j]*max(0,X[i]+X[j]-1) for j in range(m));bmin=sum((cap[j]-d[j])*max(0,-1-X[i]-X[j]) for j in range(m));B=3+X[i]**2
            par=(X[i]+sum(d[j]*X[j] for j in range(m)))%2
            rmin+=(rmin-par)%2                      # red slack has forced parity
            if rmin+bmin<=B: cols.append((i,d,rmin,bmin))
    if len({c[0] for c in cols})<m: return False
    N=len(cols);prs=[(i,j) for i in range(m) for j in range(i,m)];sr={q:N+t for t,q in enumerate(prs)};sb={q:N+len(prs)+t for t,q in enumerate(prs)};T=N+2*len(prs)
    r=[];c=[];v=[];lo=[];hi=[]
    def row(items,l,h):
        q=len(lo)
        for a,b in items:
            if b: r.append(q);c.append(a);v.append(b)
        lo.append(l);hi.append(h)
    for i in range(m): row([(t,1) for t,x in enumerate(cols) if x[0]==i],K[i],K[i])
    for i,j in prs:
        e=[(t,x[1][j]) for t,x in enumerate(cols) if x[0]==i]           # red ends (twice the lines if i==j)
        if i<j: row(e+[(t,-x[1][i]) for t,x in enumerate(cols) if x[0]==j],0,0)
        h=2 if i==j else 1;tot=K[i]*K[j] if i<j else K[i]*(K[i]-1)       # work with ordered pairs when i==j
        paths=[(t,x[1][i]*x[1][j] if i<j else x[1][i]*(x[1][i]-1)) for t,x in enumerate(cols)]
        # paths = 7*(tot-red) + (6+xi+xj)*red - slack
        row(paths+[(t,b*(1-X[i]-X[j])) for t,b in e]+[(sr[i,j],h),(sb[i,j],h)],7*tot,7*tot)
        p1=max(0,X[i]+X[j]-1);p0=max(0,-1-X[i]-X[j])
        row([(sr[i,j],h)]+[(t,-p1*b) for t,b in e],0,np.inf);row([(sb[i,j],h)]+[(t,p0*b) for t,b in e],p0*tot,np.inf)
    for i in range(m):
        S=[(z[min(i,j),max(i,j)],2 if i==j else 1) for z in (sr,sb) for j in range(m)];row(S,K[i]*(3+X[i]**2),K[i]*(3+X[i]**2))
        R=[(sr[min(i,j),max(i,j)],2 if i==j else 1) for j in range(m)];row(R+[(t,-x[2]) for t,x in enumerate(cols) if x[0]==i],0,np.inf)
        R=[(sb[min(i,j),max(i,j)],2 if i==j else 1) for j in range(m)];row(R+[(t,-x[3]) for t,x in enumerate(cols) if x[0]==i],0,np.inf)
    ub=np.full(T,np.inf)
    s=milp(np.zeros(T),constraints=LinearConstraint(coo_matrix((v,(r,c)),shape=(len(lo),T)).tocsr(),lo,hi),bounds=Bounds(0,ub),integrality=np.ones(T),options={'time_limit':tl})
    return {0:True,2:False}.get(s.status,None)
if __name__=='__main__':
    R=[]
    for n,p in enumerate(P):
        q=test(p);R.append(q);print(q,*p,flush=True)
    print(Counter(R))
