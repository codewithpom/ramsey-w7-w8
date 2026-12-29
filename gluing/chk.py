# independent count: every graph from geng, plain networkx-free search for a cycle of length K, then the wheel in the complement
import sys
from itertools import permutations
K,L,n,t=map(int,sys.argv[1:]);c1=c2=0
def hascyc(ad,S,K):
    def go(s,x,used,k):
        if k==K: return s in ad[x]
        return any(y>s and y not in used and go(s,y,used|{y},k+1) for y in ad[x]&S)
    return any(go(s,s,{s},1) for s in S)
for l in sys.stdin:
    d=[ord(ch)-63 for ch in l.strip()];bits=[(x>>(5-i))&1 for x in d[1:] for i in range(6)];ad=[set() for _ in range(n)];k=0
    for j in range(n):
        for i in range(j):
            if bits[k]: ad[i].add(j);ad[j].add(i)
            k+=1
    V=set(range(n))
    if hascyc(ad,V,K): continue
    c1+=1;co=[V-ad[i]-{i} for i in V]
    if not any(len(co[h])>=L and hascyc(co,co[h],L) for h in V): c2+=1
print('independent count: n',n,'cycle-free',c1,'also wheel-free',c2)
