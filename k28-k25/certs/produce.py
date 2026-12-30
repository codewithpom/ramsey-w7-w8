"""Producer (nothing here has to be trusted; verify.py checks all of it).
python produce.py list RESULTS_DIR OUT                         write the list of neighbourhood graphs, slowest recorded first
python produce.py node GRAPHS BASE CADICAL SECONDS KIND K A B [LITERAL ...]
    formula of graph number K with offset vectors A..B-1 (sorted representatives) and the extra literals; writes BASE.cnf and BASE.lrat.
    KIND: main | first | second:ONES,NEGATIVES,TWOS   (first and second are the last step, see README.md)
    prints one word: proof | FOUND | timeout | error; after timeout also a variable that can be used to split a single case"""
import sys,os,json,subprocess,itertools as it
from formula import Formula
def degrees(E): return [sum(u in p for p in E) for u in range(9)]
def vectors(d):
    out=[]
    def go(x,left):
        if len(x)==9:
            if x.count(1)<=7 and x.count(-2)<=1: out.append(x)
            return
        for y in (-2,-1,0,1):
            s=3-d[len(x)]-y
            if max(0,-1-y)<=s<=left: go(x+(y,),left-s)
    go((),3);return out
def reps(E):
    """smallest vector of every orbit under the symmetries of the graph"""
    d=degrees(E);G=[]
    def ext(p):
        u=len(p)
        if u==9: G.append(p);return
        for w in range(9):
            if w not in p and d[w]==d[u] and all(((v,u) in E)==((min(p[v],w),max(p[v],w)) in E) for v in range(u)): ext(p+[w])
    ext([]);return sorted({min(tuple(x[g[u]] for u in range(9)) for g in G) for x in vectors(d)})
def read(path): return [frozenset(p for p,c in zip(((i,j) for j in range(9) for i in range(j)),l) if c=='1') for l in open(path)]
OPEN=(((0,0,0,0,0,0,0,0,-1),'HCQb`rK'),((0,0,1,1,0,0,-1,-1,-1),'H?bBThY'))      # the two cases of the last step
def bits(l): v=[ord(c)-63 for c in l[1:]];return ''.join(str(v[q//6]>>(5-q%6)&1) for q in range(36))
def build(E,kind,a,b):
    R=reps(E);special=[(n,x) for n,(x,l) in enumerate(OPEN) if read_bits(l)==E]
    for n,x in special: assert x in vectors(degrees(E))
    orb=lambda x:next(r for r in R if same_orbit(E,x,r))
    if kind=='main':
        for _,x in special: R.remove(orb(x))
        return Formula(E,R[a:b])
    F=Formula(E,[orb(special[0][1])]);F.last(kind!='first',[int(t) for t in kind[7:].split(',')] if kind!='first' else None);return F
def read_bits(l): return frozenset(p for p,c in zip(((i,j) for j in range(9) for i in range(j)),bits(l)) if c=='1')
def same_orbit(E,x,r):
    def ext(p):
        u=len(p)
        return u==9 or any(w not in p and x[w]==r[u] and all(((v,u) in E)==((min(p[v],w),max(p[v],w)) in E) for v in range(u)) and ext(p+[w]) for w in range(9))
    return ext([])
def pick(F,lits):
    """variable (line or offset) whose two values both settle the most: unit propagation is tried for each"""
    val=set();occ={}
    for q,c in enumerate(F.cl):
        for a in c: occ.setdefault(a,[]).append(q)
    def run(todo,val):
        new=set();seen=lambda z:z in val or z in new
        while todo:
            a=todo.pop()
            if seen(a): continue
            if seen(-a): return None
            new.add(a)
            for q in occ.get(-a,()):
                r=0
                for z in F.cl[q]:
                    if seen(z): r=0;break
                    if not seen(-z):
                        if r: r=0;break
                        r=z
                if r: todo.append(r)
        return new
    val|=run(list(lits)+[c[0] for c in F.cl if len(c)==1],val) or set();main=set(F.e.values());best=(0,0)
    for x in list(F.e.values())+F.h+F.l:
        if x in val or -x in val: continue
        n=[run([y],val) for y in (x,-x)];n=[10**4 if m is None else sum(abs(z) in main for z in m) for m in n]
        best=max(best,(n[0]*n[1],x))
    return best[1]
def node(path,base,cadical,limit,kind,k,a,b,lits):
    F=build(read(path)[k],kind,a,b);cl=F.cl+[[x] for x in lits]
    with open(base+'.cnf','w') as f: f.write(f'p cnf {F.n} {len(cl)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in cl))
    # exit code 20 = unsatisfiable, 10 = satisfiable; everything else is not an answer
    z=subprocess.run([cadical,'-q','--lrat=1','-t',str(max(1,int(limit))),base+'.cnf',base+'.lrat'],stdout=subprocess.PIPE,text=True)
    if z.returncode==20: return 'proof'
    if os.path.exists(base+'.lrat'): os.remove(base+'.lrat')
    if z.returncode==10: open(base+'.model','w').write(z.stdout);return 'FOUND'
    return f'timeout {pick(F,lits) if b-a==1 else 0}' if z.returncode==0 else f'error {z.returncode}'
if __name__=='__main__':
    if sys.argv[1]=='node':
        path,base,cad,lim,kind=sys.argv[2:7];k,a,b,*L=map(int,sys.argv[7:]);print(node(path,base,cad,float(lim),kind,k,a,b,L));sys.exit()
    T={r[1]:r[3] for f in os.listdir(sys.argv[2]) for r in json.load(open(f'{sys.argv[2]}/{f}'))['rows']};O=[]
    for l in subprocess.run(['nauty-geng','-q','9','0:18'],capture_output=True,text=True).stdout.split():
        E=read_bits(l);nb=[{x for p in E if u in p for x in p if x!=u} for u in range(9)]
        if max(map(len,nb))<=4 and all(len(nb[u]&nb[v])<=3 for u,v in it.combinations(range(9),2)) and vectors(degrees(E)): O.append(l)
    O.sort(key=lambda l:-T.get(l,1e9));open(sys.argv[3],'w').write(''.join(bits(l)+'\n' for l in O));print(len(O),'graphs')
