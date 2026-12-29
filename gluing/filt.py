# keep graphs whose complement has no wheel: hub + cycle of length L; print histogram by edges
import sys
from collections import Counter
L=int(sys.argv[1]);out=open(sys.argv[2],'w');H=Counter();T=0
def cyc(a,s,cur,av,left):
    if left==1: return a[cur]>>s&1
    m=a[cur]&av
    while m:
        b=m&-m;m^=b
        if cyc(a,s,b.bit_length()-1,av^b,left-1): return True
    return False
def bad(c,n):
    for h in range(n):
        S=c[h]
        while bin(S).count('1')>=L:
            s=S.bit_length()-1;S^=1<<s
            if cyc(c,s,s,S,L): return True
    return False
for l in sys.stdin:
    a=list(map(int,l.split()));n=len(a);T+=1;c=[((1<<n)-1)^a[i]^(1<<i) for i in range(n)]
    if not bad(c,n): H[sum(bin(x).count('1') for x in a)//2]+=1;out.write(l)
print('total',T,'kept',sum(H.values()),sorted(H.items()))
