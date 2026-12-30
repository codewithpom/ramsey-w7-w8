"""The formula of one group of cases, exactly as described in README.md. Used by the producer only; verify.py has its own version and never imports this."""
import itertools as it
def neg_offset(h,l,z,y):                       # clause part saying "the offset is not y"
    return {1:[-h],0:[h,l],-1:[-l,z],-2:[-z]}[y]
class Formula:
    def __init__(self,E,vectors,blue=4):
        """E: blue lines (i<j) among points 0..8. vectors: allowed offsets of points 0..8. blue: limit for common blue neighbours"""
        self.cl=[];self.n=0
        self.e={(i,j):self.new() for i in range(21) for j in range(max(9,i+1),21)}
        self.h,self.l,self.z=[],[],[]
        for u in range(21): self.h.append(self.new());self.l.append(self.new());self.z.append(self.new())
        self.E=E
        for u in range(21): self.cl+=[[-self.h[u],-self.l[u]],[-self.z[u],self.l[u]]]
        for u in range(21): self.equal([self.b(u,w) for w in range(22) if w!=u]+[-self.l[u],-self.z[u],self.h[u]],11)
        self.vectors(vectors)
        self.atmost(self.h,7);self.atmost(self.l,10);self.atmost(self.z,1)
        for u,v in it.combinations(range(22),2):
            W=[w for w in range(22) if w not in (u,v)]
            for want,k in ((True,blue),(False,7)): self.atmost([self.both(self.b(u,w),self.b(v,w),want) for w in W],k)
        for u in range(9,20):
            pre=[]
            for w in range(8,-1,-1):
                p,q,t=self.b(w,u),self.b(w,u+1),self.new();self.cl+=[pre+[p,-q],pre+[p,q,t],pre+[-p,-q,t]];pre=[-t]
    def new(self): self.n+=1;return self.n
    def b(self,i,j):                           # is line ij blue? True, False or a variable
        if i>j: i,j=j,i
        return i<9 if j==21 else (i,j) in self.E if j<9 else self.e[i,j]
    def both(self,p,q,want):
        L=[]
        for a in (p,q):
            if a is True or a is False:
                if a is not want: return False
            else: L.append(a if want else -a)
        if not L: return True
        if len(L)==1: return L[0]
        t=self.new();self.cl.append([-L[0],-L[1],t]);return t
    def atmost(self,L,k,g=()):                 # at most k of L, unless one of the literals g is true
        g=list(g);k-=sum(a is True for a in L);L=[a for a in L if a is not True and a is not False]
        if k<0: self.cl.append(g);return
        if len(L)<=k: return
        if k==0: self.cl+=[g+[-a] for a in L];return
        old=None
        for i,a in enumerate(L):
            if i==len(L)-1: self.cl.append(g+[-a,-old[k-1]]);break
            s=[self.new() for _ in range(min(k,i+1))];self.cl.append([-a,s[0]])
            if old:
                self.cl+=[[-p,q] for p,q in zip(old,s)]+[[-a,-old[j-1],s[j]] for j in range(1,len(s))]
                if len(old)==k: self.cl.append(g+[-a,-old[k-1]])
            old=s
    def atleast(self,L,k,g=()): self.atmost([(not a) if isinstance(a,bool) else -a for a in L],len(L)-k,g)
    def equal(self,L,k,g=()): self.atmost(L,k,g);self.atleast(L,k,g)
    def conj(self,p,q):                        # variable equal to "p and q"
        if p is False or q is False: return False
        if p is True: return q
        if q is True: return p
        if (p,q) not in self.memo: t=self.new();self.memo[p,q]=t;self.cl+=[[-t,p],[-t,q],[t,-p,-q]]
        return self.memo[p,q]
    def last(self,only,counts):
        """extra rules of the last step: every point with 12 red lines has one of the open neighbourhoods. only: just the one with (minus ones, ones) = (3,2)"""
        self.memo={}
        if counts:
            for L,k in zip((self.h,self.l,self.z),counts): self.equal(L,k)
        for u in range(21):
            g=[self.h[u],self.l[u]];W=[w for w in range(21) if w!=u]
            for w in W:
                b=self.b(u,w)
                if b is not False: self.cl.append(g+([] if b is True else [-b])+[-self.z[w]])
            lo=[self.conj(self.b(u,w),self.l[w]) for w in W];hi=[self.conj(self.b(u,w),self.h[w]) for w in W]
            if only: self.equal(lo,3,g);self.equal(hi,2,g)
            else:
                y=self.new();self.atleast(lo,1,g);self.atmost(lo,3,g);self.atmost(hi,2,g)
                self.equal(lo,3,g+[-y]);self.equal(hi,2,g+[-y]);self.atmost(lo,1,g+[y]);self.atmost(hi,0,g+[y])
            for w in W:
                b=self.b(u,w)
                if b is False: continue
                com=[self.conj(self.b(min(u,w),v),self.b(max(u,w),v)) for v in range(22) if v not in (u,w)]
                self.atleast(com+[self.h[w],-self.l[w]],4,g+([] if b is True else [-b]))
    def vectors(self,V):
        V=set(V);pre={v[:i] for v in V for i in range(10)}
        for p in sorted(pre,key=lambda p:(len(p),p)):
            if len(p)==9: continue
            for y in (-2,-1,0,1):
                if p+(y,) not in pre: self.cl.append([a for u,x in enumerate(p+(y,)) for a in neg_offset(self.h[u],self.l[u],self.z[u],x)])
    def dimacs(self): return f'p cnf {self.n} {len(self.cl)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in self.cl)
