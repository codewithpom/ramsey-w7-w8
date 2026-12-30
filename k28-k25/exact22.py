"""Exact integer recheck (OR-Tools CP-SAT, integers only) of both pattern steps: edge/budget test (as ilp3.py) and second-moment test (as prof.py)."""
import sys,itertools as it
from collections import Counter
from multiprocessing import Pool
from ortools.sat.python import cp_model
def solve(M,t=120):
    s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.max_time_in_seconds=t;return {cp_model.OPTIMAL:True,cp_model.FEASIBLE:True,cp_model.INFEASIBLE:False}.get(s.solve(M))
def edge(p):
    cl=sorted(Counter(p).items());m=len(cl);M=cp_model.CpModel();e={}
    for i in range(m):
        for j in range(i,m): k=cl[i][1]*cl[j][1] if i!=j else cl[i][1]*(cl[i][1]-1)//2;e[i,j]=e[j,i]=M.new_int_var(0,k,'')
    for i,(a,k) in enumerate(cl):
        M.add(sum((2 if i==j else 1)*e[i,j] for j in range(m))==k*(12+a));cost=0
        for j,(w,q) in enumerate(cl):
            tot=k*q if i!=j else k*(k-1);h=2 if i==j else 1;cost+=max(0,a+w-1)*h*e[i,j]+max(0,-1-a-w)*(tot-h*e[i,j])
        M.add(cost<=k*(3+a*a))
    return solve(M)
def moment(p):
    cl=sorted(Counter(p).items());m=len(cl);X=[a for a,_ in cl];K=[k for _,k in cl];M=cp_model.CpModel();C=[]
    for i in range(m):
        cap=[K[j]-(i==j) for j in range(m)]
        for d in it.product(*(range(c+1) for c in cap)):
            if sum(d)!=12+X[i]: continue
            r=sum(d[j]*max(0,X[i]+X[j]-1) for j in range(m));b=sum((cap[j]-d[j])*max(0,-1-X[i]-X[j]) for j in range(m))
            r+=(r-X[i]-sum(d[j]*X[j] for j in range(m)))%2
            if r+b<=3+X[i]**2: C.append((i,d,r,b))
    n=[M.new_int_var(0,K[c[0]],'') for c in C];R={};B={}
    for i in range(m):
        for j in range(i,m): R[i,j]=R[j,i]=M.new_int_var(0,400,'');B[i,j]=B[j,i]=M.new_int_var(0,400,'')
    for i in range(m):
        T=[t for t,c in enumerate(C) if c[0]==i];M.add(sum(n[t] for t in T)==K[i]);h=lambda j:2 if i==j else 1
        M.add(sum(h(j)*(R[i,j]+B[i,j]) for j in range(m))==K[i]*(3+X[i]**2))
        M.add(sum(h(j)*R[i,j] for j in range(m))>=sum(C[t][2]*n[t] for t in T));M.add(sum(h(j)*B[i,j] for j in range(m))>=sum(C[t][3]*n[t] for t in T))
        for j in range(i,m):
            red=sum(C[t][1][j]*n[t] for t in T);tot=K[i]*K[j] if i<j else K[i]*(K[i]-1)
            if i<j: M.add(red==sum(C[t][1][i]*n[t] for t,c in enumerate(C) if c[0]==j))
            paths=sum((c[1][i]*c[1][j] if i<j else c[1][i]*(c[1][i]-1))*n[t] for t,c in enumerate(C))
            M.add(paths==7*(tot-red)+(6+X[i]+X[j])*red-h(j)*(R[i,j]+B[i,j]))
            M.add(h(j)*R[i,j]>=max(0,X[i]+X[j]-1)*red);M.add(h(j)*B[i,j]>=max(0,-1-X[i]-X[j])*(tot-red))
    return solve(M)
if __name__=='__main__':
    P=[tuple(map(int,l.split())) for l in open('pats.txt')]
    with Pool(2) as pool:
        e=pool.map(edge,P,100);print('edge test',len(P),Counter(e),flush=True);Q=[p for p,q in zip(P,e) if q is not False]
        print('same 359 as before:',set(Q)=={tuple(map(int,l.split())) for l in open('pats2.txt')},flush=True)
        f=pool.map(moment,Q,1);print('moment test',Counter(f));S={p for p,q in zip(Q,f) if q is not False}
        old={tuple(map(int,l.split()[1:])) for l in open('prof.txt') if l.startswith('True')};print('same 52 as before:',S==old,len(S),'undecided',[p for p,q in zip(Q,f) if q is None][:5])
