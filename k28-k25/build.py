"""Given slack graph N (every point degree 3), is there a 12-regular red graph A with (common red) + a_uv = 7 - N_uv and AN = NA ?"""
import sys,time
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
def build(N,sym=True):
    n=len(N);V={};k=0
    for u in range(n):
        for v in range(u): k+=1;V[u,v]=V[v,u]=k
    top=k;cl=[]
    def eq(L,b):
        nonlocal top
        if b<0 or b>len(L): cl.append([]);return
        if b==0: cl.extend([-x] for x in L);return
        if b==len(L): cl.extend([x] for x in L);return
        e=CardEnc.equals(L,b,top_id=top,encoding=EncType.seqcounter);top=max(top,e.nv);cl.extend(e.clauses)
    for u in range(n): eq([V[u,w] for w in range(n) if w!=u],12)
    for u in range(n):
        for v in range(u):
            L=[V[u,v]]
            for w in range(n):
                if w in(u,v): continue
                a,b=V[u,w],V[v,w];top+=1;cl+=[[-a,-b,top],[a,-top],[b,-top]];L.append(top)
            eq(L,7-N[u][v])
            # (AN)_uv = (NA)_uv, using small multisets; a_uu = 0
            l=[V[u,w] for w in range(n) for _ in range(N[w][v]) if w!=u];r=[V[w,v] for w in range(n) for _ in range(N[u][w]) if w!=v]
            for x in list(l):
                if x in r: l.remove(x);r.remove(x)
            if l or r:
                m=len(l)+len(r)
                for bits in range(1<<m):
                    lb=[bits>>i&1 for i in range(len(l))];rb=[bits>>(len(l)+i)&1 for i in range(len(r))]
                    if sum(lb)!=sum(rb): cl.append([(-x if z else x) for x,z in zip(l+r,lb+rb)])
    if any(not c for c in cl): return False,None
    s=Solver('cadical195',bootstrap_with=cl);r=s.solve()
    if not r: return r,None
    m=set(s.get_model());return True,[[1 if u!=v and V[u,v] in m else 0 for v in range(n)] for u in range(n)]
def read(l):
    n,s=l.split();n=int(n);N=[[0]*n for _ in range(n)];k=0
    for i in range(n):
        for j in range(i): N[i][j]=N[j][i]=int(s[k]);k+=1
    return N
if __name__=='__main__':
    # self-test: Paley-type positive control via N taken from a real regular graph is not available at n=22; use identity on result instead
    for l in open(sys.argv[1]):
        t=time.time();r,A=build(read(l));print('colouring exists:',r,f'{time.time()-t:.1f}s',flush=True)
        if A: open('../FOUND_22.txt','w').write('\n'.join(''.join('-' if i==j else ('0' if A[i][j] else '1') for j in range(22)) for i in range(22))+'\n')
