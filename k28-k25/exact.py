from fractions import Fraction
from math import isqrt
import subprocess
def det(M):
    n=len(M);M=[r[:] for r in M];s=1;pr=1
    for k in range(n-1):
        if M[k][k]==0:
            for i in range(k+1,n):
                if M[i][k]: M[k],M[i]=M[i],M[k];s=-s;break
            else: return 0
        for i in range(k+1,n):
            for j in range(k+1,n): M[i][j]=(M[i][j]*M[k][k]-M[i][k]*M[k][j])//pr
        pr=M[k][k]
    return s*M[-1][-1]
def sq(x): return x>=0 and isqrt(x)**2==x
if __name__=='__main__':
    for n in (8,10,12,14):
        b=open(f'C{n}.bin','rb').read();sz=3*n;c=0;T=0
        for o in range(0,len(b),sz):
            N=[[0]*n for _ in range(n)];k=b[o:o+sz]
            for i in range(0,sz,2): N[k[i]][k[i+1]]+=1;N[k[i+1]][k[i]]+=1
            assert all(sum(r)==3 for r in N)
            c+=sq(det([[21*(i==j)-4*N[i][j] for j in range(n)] for i in range(n)]));T+=1
        p=len(subprocess.run(['./filt',str(n)],capture_output=True,text=True).stdout.split('\n'))-1
        print(n,T,'exact squares',c,'filter',p)
