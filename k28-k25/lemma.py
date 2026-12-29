import numpy as np
rng=np.random.default_rng(1);n=22;J=np.ones((n,n),int);I=np.eye(n,dtype=int)
for t in range(2000):
    A=np.triu((rng.random((n,n))<rng.uniform(.3,.8)).astype(int),1);A=A+A.T;B=J-I-A
    r=A.sum(1);x=r-12;X=np.diag(x);M=A-X
    G=7*J+5*I-M@M-M                      # definition
    assert (G.sum(1)==3).all() and (np.diag(G)==-x*x).all()
    red=A@A;blue=B@B
    for u in range(n):
        for v in range(n):
            if u==v: continue
            s=x[u]+x[v]
            # red<=7 and blue<=4  <=>  G_uv >= loss_uv
            loss=max(0,s-1) if A[u,v] else max(0,-1-s)
            assert (red[u,v]<=7 and blue[u,v]<=4)==(G[u,v]>=loss),(u,v)
print('identity and equivalence hold on 2000 random colourings')
