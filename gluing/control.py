# the method must succeed when a colouring exists: cut the 19-point colouring at each point and glue it back
import sys
sys.path.insert(0,'.')
from glue import glue
W=[l.strip().replace(' ','') for l in open('../witness19.txt') if l.strip() and l.strip()[0] in '01-.x*']
n=len(W);print('size',n,len(W[0]));A=[[0 if i==j else int(W[i][j]) for j in range(n)] for i in range(n)]
from itertools import combinations
def nocyc(C,col,L):
    ad=[{y for y in range(n) if y!=x and C[x][y]==col} for x in range(n)]
    def go(S,s,x,u,k): return s in ad[x] if k==L else any(y>s and y not in u and go(S,s,y,u|{y},k+1) for y in ad[x]&S)
    return not any(go(ad[h],s,s,{s},1) for h in range(n) for s in ad[h])
for v in range(n):
    R=[x for x in range(n) if x!=v and A[v][x]==0];B=[x for x in range(n) if x!=v and A[v][x]==1]
    g=[sum(1<<j for j,y in enumerate(R) if y!=x and A[x][y]==0) for x in R];h=[sum(1<<j for j,y in enumerate(B) if y!=x and A[x][y]==1) for x in B]
    q,t,k,C=glue(g,h,60,v);print(v,len(R),len(B),q,f'{t:.1f}s',C and nocyc(C,0,6) and nocyc(C,1,7),flush=True)
