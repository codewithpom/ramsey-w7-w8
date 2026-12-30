# identities used in prof.py, on random colourings (slack may be negative there)
import random
for q in range(400):
    n=22;pr=random.random();A=[[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i): A[i][j]=A[j][i]=int(random.random()<pr)
    r=[sum(a) for a in A];x=[k-12 for k in r];c=lambda u,v:sum(A[u][w]&A[v][w] for w in range(n))
    g=[[0 if u==v else ((6+x[u]+x[v]) if A[u][v] else 7)-c(u,v) for v in range(n)] for u in range(n)]
    for u in range(n):
        assert sum(g[u])==3+x[u]**2
        assert (sum(g[u][v] for v in range(n) if A[u][v])-x[u]-sum(x[v] for v in range(n) if A[u][v]))%2==0
    lab=[random.randrange(3) for _ in range(n)]     # any grouping works for the path count
    for i in range(3):
        for j in range(i,3):
            U=[(u,v) for u in range(n) for v in range(n) if u!=v and lab[u]==i and lab[v]==j]
            d=lambda w,k:sum(A[w][z] for z in range(n) if lab[z]==k)
            lhs=sum(d(w,i)*d(w,j) if i!=j else d(w,i)*(d(w,i)-1) for w in range(n))
            assert lhs==sum(((6+x[u]+x[v]) if A[u][v] else 7)-g[u][v] for u,v in U)
print('all identities hold')
