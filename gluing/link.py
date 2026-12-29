"""Neighbourhood limits for R(W7,W8) on 20 points.
red link : the red neighbours of a point span no red C6, and the whole has no blue W8 (nor red W7, implied)
blue link: the blue neighbours of a point span no blue C7, and no red W7."""
import sys,time,random,itertools as it
from pysat.solvers import Solver
def cycles(ad,S,L,rnd,cap):
    out=[]
    def go(p,used):
        x=p[-1]
        if len(p)==L: return p[0] in ad[x]
        q=[y for y in ad[x] if y in S and y not in used];rnd.shuffle(q)
        for y in q:
            p.append(y);used.add(y)
            if go(p,used): return True
            p.pop();used.discard(y)
        return False
    st=list(S);rnd.shuffle(st)
    for s in st:
        p=[s]
        if go(p,{s}): out.append(p)
        elif len(out)==0: S=S-{s}
        if len(out)>=cap: break
    return out
def run(m,kind,limit=200,seed=1):
    # kind 'red': no red C6, no blue W8 ; 'blue': no blue C7, no red W7
    rnd=random.Random(seed);V=[[0]*m for _ in range(m)];k=0
    for i in range(m):
        for j in range(i): k+=1;V[i][j]=V[j][i]=k
    s=Solver('cadical153');t=time.time();seen=set()
    cc,cl=(0,6) if kind=='red' else (1,7); wc,wl=(1,7) if kind=='red' else (0,6)
    def add(col,E):
        c=tuple(sorted((-V[a][b] if col else V[a][b]) for a,b in E))
        if c not in seen: seen.add(c);s.add_clause(c)
    for q in range(1,m-1): s.add_clause([-V[0][q],V[0][q+1]])      # sort lines at point 0
    while time.time()-t<limit:
        r=s.solve()
        if r is False: return 'impossible',time.time()-t,None
        mod=set(x for x in s.get_model() if x>0);A=[[None if i==j else int(V[i][j] in mod) for j in range(m)] for i in range(m)]
        ad=[[set(y for y in range(m) if y!=x and A[x][y]==c) for x in range(m)] for c in (0,1)]
        found=0
        for p in cycles(ad[cc],set(range(m)),cl,rnd,12): add(cc,[(p[i],p[i-1]) for i in range(cl)]);found+=1
        for h in range(m):
            for p in cycles(ad[wc],set(ad[wc][h]),wl,rnd,4): add(wc,[(p[i],p[i-1]) for i in range(wl)]+[(h,x) for x in p]);found+=1
        if not found: return 'possible',time.time()-t,A
    return 'timeout',limit,None
if __name__=='__main__':
    for kind,ms in (('blue',range(10,14)),('red',range(12,17))):
        for m in ms:
            r=run(m,kind,120);print(kind,'neighbours =',m,r[0],f'{r[1]:.1f}s',flush=True)
            if r[0]!='possible': break
