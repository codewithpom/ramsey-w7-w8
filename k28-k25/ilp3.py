import numpy as np
from collections import Counter
from scipy.optimize import milp,LinearConstraint,Bounds
P=[tuple(map(int,l.split())) for l in open('pats.txt')]
def feas(p):
    cl=sorted(Counter(p).items());m=len(cl);pid={};ub=[]
    for i in range(m):
        for j in range(i,m): pid[i,j]=len(ub);ub.append(cl[i][1]*cl[j][1] if i!=j else cl[i][1]*(cl[i][1]-1)//2)
    A=[];lo=[];hi=[]
    for i,(a,k) in enumerate(cl):
        r=np.zeros(len(ub));l=np.zeros(len(ub));const=0
        for j,(w,q) in enumerate(cl):
            v=pid[min(i,j),max(i,j)];mult=2 if i==j else 1;tot=k*q if i!=j else k*(k-1)
            r[v]+=mult;p1=max(0,a+w-1);p0=max(0,-1-a-w);l[v]+=mult*(p1-p0);const+=p0*tot
        A+=[r,l];lo+=[k*(12+a),-np.inf];hi+=[k*(12+a),k*(3+a*a)-const]
    s=milp(np.zeros(len(ub)),constraints=LinearConstraint(np.array(A),lo,hi),bounds=Bounds(0,ub),integrality=np.ones(len(ub)))
    assert s.status in (0,2),s.message
    return s.status==0
g=[p for p in P if feas(p)];open('pats2.txt','w').writelines(' '.join(map(str,p))+'\n' for p in g)
print(len(P),'->',len(g));print('max offset',Counter(p[0] for p in g),'min',Counter(p[-1] for p in g));print('fewest zeros',min(p.count(0) for p in g))
