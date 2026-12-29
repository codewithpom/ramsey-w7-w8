# second route to the 11- and 12-point lists: start from geng's complete 10-point graphs, add a point of smallest degree, separate code, canonical form by nauty-labelg
import sys,subprocess
K,L,n0,n1,t=map(int,sys.argv[1:6])
th={n1:t}
for n in range(n1,n0,-1): th[n-1]=min(e-2*e//n for e in range(th[n],n*(n-1)//2+1))
def dec(l):
    n=ord(l[0])-63;b=[(ord(c)-63)>>(5-i)&1 for c in l[1:] for i in range(6)];a=[0]*n;k=0
    for j in range(n):
        for i in range(j):
            if b[k]: a[i]|=1<<j;a[j]|=1<<i
            k+=1
    return a
def enc(a):
    n=len(a);b=[a[i]>>j&1 for j in range(n) for i in range(j)];b+=[0]*(-len(b)%6)
    return chr(63+n)+''.join(chr(63+sum(b[i+q]<<(5-q) for q in range(6))) for i in range(0,len(b),6))
def paths(a,s,k):
    # pairs of ends of paths with k points starting at s
    out=0;st=[(s,1<<s,1)]
    while st:
        x,u,c=st.pop()
        if c==k: out|=1<<x;continue
        m=a[x]&~u
        while m: y=(m&-m).bit_length()-1;m&=m-1;st.append((y,u|1<<y,c+1))
    return out
def ring(a,S,k):
    b=[x&S if S>>i&1 else 0 for i,x in enumerate(a)]
    return any(S>>s&1 and paths(b,s,k)&b[s] for s in range(len(a)))
def level(n):
    if n==n0:
        p=subprocess.Popen(['/usr/bin/nauty-geng','-q',str(n),f'{th[n]}:{n*(n-1)//2 if n<9 else 26}'],stdout=subprocess.PIPE,text=True);q=subprocess.run(['./ringfree',str(K)],stdin=p.stdout,capture_output=True,text=True);return q.stdout.split()
    new=set()
    for l in level(n-1):
        a=dec(l);e=sum(bin(x).count('1') for x in a)//2;P=[paths(a,s,K-1) for s in range(n-1)]   # new ring uses new point z: z,s..t with K-1 old points
        for d in range(max(0,th[n]-e),n):
            if d*n>2*(e+d): break
            def go(i,S,c):
                if c==d: yield S;return
                for s in range(i,n-1):
                    if not P[s]&S: yield from go(s+1,S|1<<s,c+1)
            for S in go(0,0,0): new.add(enc([x|((S>>i&1)<<(n-1)) for i,x in enumerate(a)]+[S]))
    return sorted(set(subprocess.run(['/usr/bin/nauty-labelg','-q'],input='\n'.join(sorted(new))+'\n',capture_output=True,text=True).stdout.split()))
F=level(n1);keep=0
for l in F:
    a=dec(l);V=(1<<n1)-1;c=[V&~x&~(1<<i) for i,x in enumerate(a)];keep+=not any(ring(c,c[h],L) for h in range(n1))
print('points',n1,'lines >=',t,'thresholds',th,'ring-free',len(F),'also wheel-free',keep)
