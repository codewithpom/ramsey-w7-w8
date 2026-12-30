"""Independent checker for the 22-point certificates. Standard library only; shares no code with produce.py, formula.py, second22.py or last22.py.
python verify.py lists GRAPHS PATTERNS                                                      are the case lists complete?
python verify.py shard GRAPHS PATTERNS CAKE_LPR M N OUT CADICAL KEEPDIR JOBS SECONDS MINUTES [ITEM ...]   prove, check and record one share
python verify.py total GRAPHS PATTERNS OUT...                                               all shares together: is everything covered?
The formula given to the proof checker is always rebuilt here. The producer's formula must be identical to it, clause by clause."""
import sys,os,json,gzip,hashlib,shutil,subprocess,tempfile,time
from multiprocessing import Pool
from itertools import combinations
HERE=os.path.dirname(os.path.abspath(__file__));PAIRS=[(i,j) for j in range(9) for i in range(j)];OFFSETS=(-2,-1,0,1)
class Bad(Exception): pass
def need(ok,why):
    if not ok: raise Bad(why)
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

# ---------- the case list ----------
def neighbours(line):
    need(len(line)==36 and set(line)<={'0','1'},'bad graph line');A=[0]*9
    for (i,j),c in zip(PAIRS,line):
        if c=='1': A[i]|=1<<j;A[j]|=1<<i
    return tuple(A)
def slack_vectors(deg):
    """all offset vectors of the nine blue neighbours: slack 3-d-x at least max(0,-1-x) each, at most 3 together; at most 7 ones and one -2"""
    part=[((),0)]
    for d in deg: part=[(x+(y,),s+3-d-y) for x,s in part for y in OFFSETS if 3-d-y>=0 and 3-d-y>=-1-y and s+3-d-y<=3]
    return [x for x,_ in part if sum(y==1 for y in x)<8 and sum(y==-2 for y in x)<2]
def refine(A,n,col):
    while True:
        sig=[(col[v],tuple(sorted(col[w] for w in range(n) if A[v]>>w&1))) for v in range(n)];o={s:i for i,s in enumerate(sorted(set(sig)))};new=[o[s] for s in sig]
        if len(o)==len(set(col)): return new
        col=new
def canon(A,n):
    """a form that is equal exactly for graphs that differ only by naming (individualise and refine, smallest result)"""
    best=None;stack=[refine(A,n,[0]*n)]
    while stack:
        col=stack.pop();cell=None
        for c in range(max(col)+1):
            m=[v for v in range(n) if col[v]==c]
            if len(m)>1 and (cell is None or len(m)<len(cell)): cell=m
        if cell is None:
            at=sorted(range(n),key=lambda v:col[v]);f=tuple(sum((A[at[i]]>>at[j]&1)<<j for j in range(i)) for i in range(n))
            if best is None or f<best: best=f
            continue
        same=all(A[v]&~(1<<w)==A[w]&~(1<<v) for v,w in combinations(cell,2))      # interchangeable points: one choice is enough
        for v in cell[:1] if same else cell: stack.append(refine(A,n,[2*c+(w!=v) for w,c in enumerate(col)]))
    return best
def all_graphs():
    """every graph on 9 points with at most 4 lines at a point, at most 3 common neighbours for each pair and some offset vector, up to naming.
    The first two conditions stay true when a point is removed, so adding points one at a time reaches everything."""
    level={canon((0,),1):(0,)}
    for n in range(1,9):
        new={}
        for A in level.values():
            free=[v for v in range(n) if A[v].bit_count()<4]
            for k in range(5):
                for S in combinations(free,k):
                    m=sum(1<<v for v in S)
                    if any((A[v]&m).bit_count()>3 for v in range(n)) or any((A[v]&A[w]).bit_count()>2 for v,w in combinations(S,2)): continue
                    B=tuple(A[v]|(m>>v&1)<<n for v in range(n))+(m,)
                    if n==8 and not slack_vectors([b.bit_count() for b in B]): continue
                    new.setdefault(canon(B,n+1),B)
        level=new
    return set(level)
def symmetries(A):
    G=[()]
    for u in range(9): G=[p+(w,) for p in G for w in range(9) if w not in p and all((A[u]>>v&1)==(A[w]>>p[v]&1) for v in range(u))]
    return G
LAST=(('000100010010100011100001110011001100',(0,0,0,0,0,0,0,0,-1),(1,0)),        # the two cases of the last step: graph, offsets, (minus ones, ones)
      ('000000100011000011010101101001011010',(0,0,1,1,0,0,-1,-1,-1),(3,2)))
def smallest(x,G): return min(tuple(x[p[u]] for u in range(9)) for p in G)
def cases(A,line):
    """representatives of the offset vectors of a graph, sorted; the case of the last step (if this graph has it) separately"""
    G=symmetries(A);R=sorted({smallest(x,G) for x in slack_vectors([a.bit_count() for a in A])});S=[smallest(x,G) for l,x,_ in LAST if l==line]
    need(all(x in R for x in S),'case of the last step is not in the list');return [x for x in R if x not in S],S
def patterns(path):
    P=[tuple(map(int,l.split())) for l in open(path)];need(P and all(len(p)==22 for p in P),'bad pattern file')
    for p in P: need(set(p)<=set(OFFSETS) and p.count(0)>0 and p.count(1)<=7 and p.count(-2)<=1 and p.count(-1)+p.count(-2)<=10,'a pattern breaks the limits used in the formulas')
    return P
def second_counts(P):
    """(ones, negatives, twos) that contain the (3,2) neighbourhood: at least two ones and three minus ones"""
    return sorted({(p.count(1),p.count(-1)+p.count(-2),p.count(-2)) for p in P if p.count(1)>1 and p.count(-1)>2})
def lists(graphs,pats):
    L=open(graphs).read().split('\n');need(L.pop()=='','unfinished graph list');A=[neighbours(l) for l in L];C=[canon(a,9) for a in A];W=all_graphs()
    need(len(set(C))==len(C),'a graph is listed twice');need(set(C)==W,f'graph list is wrong: {len(W-set(C))} missing, {len(set(C)-W)} not needed')
    n=0;special=0
    for a,l in zip(A,L): R,S=cases(a,l);n+=len(R)+len(S);special+=len(S)
    need(special==len(LAST),'the cases of the last step do not belong to listed graphs');P=patterns(pats)
    return {'graphs':len(L),'offset_cases':n,'patterns':len(P),'last_step_patterns':len(second_counts(P))}
def items(graphs,pats):
    """work list: last step first, then the graphs in file order"""
    return ['first']+['second:%d,%d,%d'%c for c in second_counts(patterns(pats))]+[f'main:{k}' for k in range(sum(1 for _ in open(graphs)))]

# ---------- the formula ----------
class Rules:
    """Clauses, together with the meaning of every new variable, so that any colouring can be extended and tested (value)."""
    def __init__(s): s.clauses=[];s.meaning=[];s.top=0;s.names={}
    def fresh(s,*what): s.top+=1;s.meaning.append(what);return s.top
    def add(s,*lits): s.clauses.append(list(lits))
    def some(s,lits):
        """clause that may contain constants"""
        if True not in [x for x in lits if type(x) is bool]: s.add(*[x for x in lits if type(x) is not bool])
    def no_more_than(s,k,lits,unless=()):
        """running count: variable (i,j) means 'at least j of the first i are true', needed in one direction only"""
        k-=sum(x is True for x in lits);X=[x for x in lits if type(x) is not bool];n=len(X)
        if k<0: s.add(*unless);return
        if k>=n: return
        if k==0:
            for x in X: s.add(*unless,-x)
            return
        before=[]
        for i in range(1,n+1):
            x=X[i-1]
            if i<n:
                now=[s.fresh('count',X[:i],j) for j in range(1,min(i,k)+1)];s.add(-x,now[0])
                for j in range(len(before)): s.add(-before[j],now[j])
                for j in range(1,len(now)): s.add(-x,-before[j-1],now[j])
            if i>k: s.add(*unless,-x,-before[k-1])
            before=now
    def exactly(s,k,lits,unless=()): s.no_more_than(k,lits,unless);s.no_fewer_than(k,lits,unless)
    def no_fewer_than(s,k,lits,unless=()): s.no_more_than(len(lits)-k,[opposite(x) for x in lits],unless)
    def both(s,p,q,full):
        """a variable that is true when p and q are; with full also only then (and used again for the same p, q)"""
        if p is False or q is False: return False
        if p is True: return q
        if q is True: return p
        if full and (p,q) in s.names: return s.names[p,q]
        t=s.fresh('and',p,q)
        if full: s.names[p,q]=t;s.add(-t,p);s.add(-t,q);s.add(t,-p,-q)
        else: s.add(-p,-q,t)
        return t
    def value(s,known):
        """extend values of the first variables by the meanings; returns the list of broken clauses"""
        V=[None]+list(known);T=lambda x:V[x] if x>0 else not V[-x]
        for w in s.meaning[len(known):]:
            V.append(sum(map(T,w[1]))>=w[2] if w[0]=='count' else T(w[1]) and T(w[2]) if w[0]=='and' else all(T(p)==T(q) for p,q in w[1]))
        return [c for c in s.clauses if not any(map(T,c))]
def opposite(x): return (not x) if type(x) is bool else -x
def formula(A,vectors,blue=4,last=None):
    """points 0..8: blue neighbours of point 21 with blue lines A; 9..20: its red neighbours. blue: limit for common blue neighbours.
    last: None, 'first' or 'second:a,b,c'. Returns the rules and the line variables"""
    s=Rules();line={}
    for i in range(21):
        for j in range(i+1,21):
            if j>8: line[i,j]=line[j,i]=s.fresh('line',i,j)
    for i in range(22):
        for j in range(22):
            if i!=j and (i,j) not in line: line[i,j]=(min(i,j)<9) if 21 in (i,j) else bool(A[i]>>j&1)
    one,neg,two=zip(*[(s.fresh('one',u),s.fresh('neg',u),s.fresh('two',u)) for u in range(21)])
    for u in range(21): s.add(-one[u],-neg[u]);s.add(-two[u],neg[u])
    for u in range(21): s.exactly(11,[line[u,w] for w in range(22) if w!=u]+[-neg[u],-two[u],one[u]])       # blue lines at u = 9 - offset
    differs=lambda u,y:[-one[u]] if y==1 else [-two[u]] if y==-2 else [one[u],neg[u]] if y==0 else [-neg[u],two[u]]
    starts=[{x[:n] for x in vectors} for n in range(10)]
    for n in range(9):
        for p in sorted(starts[n]):
            for y in OFFSETS:
                if p+(y,) not in starts[n+1]: s.add(*[z for u,q in enumerate(p+(y,)) for z in differs(u,q)])
    s.no_more_than(7,one);s.no_more_than(10,neg);s.no_more_than(1,two)
    for u in range(22):
        for v in range(u+1,22):
            others=[w for w in range(22) if w!=u and w!=v]
            s.no_more_than(blue,[s.both(line[u,w],line[v,w],False) for w in others])
            s.no_more_than(7,[s.both(opposite(line[u,w]),opposite(line[v,w]),False) for w in others])
    for u in range(9,20):                                                 # lines to 8,7,..,0 as a word, 1 before 0: word(u) >= word(u+1)
        eq=[];sofar=[]
        for w in range(8,-1,-1):
            p,q=line[w,u],line[w,u+1];sofar=sofar+[(p,q)];t=s.fresh('same',sofar);s.add(*eq,p,-q);s.add(*eq,p,q,t);s.add(*eq,-p,-q,t);eq=[-t]
    if last: last_rules(s,line,one,neg,two,last)
    return s,line
def last_rules(s,line,one,neg,two,last):
    """every point u with offset 0 has a neighbourhood that is still open: no blue neighbour with offset -2; (minus ones, ones) among them is (3,2),
    or (1,0) while the first case is open; and exactly 3 - offset(w) common blue neighbours with each blue neighbour w"""
    if last!='first':
        for k,lits in zip(map(int,last.split(':')[1].split(',')),(one,neg,two)): s.exactly(k,lits)
    for u in range(21):
        not0=[one[u],neg[u]];rest=[w for w in range(21) if w!=u]
        for w in rest: s.some(not0+[opposite(line[u,w]),-two[w]])
        N=[s.both(line[u,w],neg[w],True) for w in rest];O=[s.both(line[u,w],one[w],True) for w in rest]
        if last=='first':
            y=s.fresh('count',[z for z in N if type(z) is not bool],2-sum(z is True for z in N))         # y: this point is of the (3,2) kind
            s.no_fewer_than(1,N,not0);s.no_more_than(3,N,not0);s.no_more_than(2,O,not0)
            s.exactly(3,N,not0+[-y]);s.exactly(2,O,not0+[-y]);s.no_more_than(1,N,not0+[y]);s.no_more_than(0,O,not0+[y])
        else: s.exactly(3,N,not0);s.exactly(2,O,not0)
        for w in rest:
            if line[u,w] is False: continue
            a,b=min(u,w),max(u,w);C=[s.both(line[a,v],line[b,v],True) for v in range(22) if v not in (u,w)]
            s.no_fewer_than(4,C+[one[w],-neg[w]],not0+([] if line[u,w] is True else [-line[u,w]]))
def text(s,extra=()):
    c=s.clauses+[[x] for x in extra];return f'p cnf {s.top} {len(c)}\n'+''.join(' '.join(map(str,x))+' 0\n' for x in c)
def compare(path,own):
    need(os.path.isfile(path),'no formula');t=open(path).read()
    if t!=own:
        for n,(x,y) in enumerate(zip(t.split('\n'),own.split('\n'))): need(x==y,f'line {n+1} of the formula is "{x[:40]}", must be "{y[:40]}"')
        raise Bad('formula has the wrong length')

# ---------- proofs ----------
def proof(cake,base,own):
    """compare the producer's formula with ours, then run the verified checker on ours"""
    compare(base+'.cnf',own);need(os.path.isfile(base+'.lrat'),'no proof')
    with open(base+'.chk','w') as f: f.write(own)
    try: p=subprocess.run([cake,'--CML_HEAP_SIZE=2500','--CML_STACK_SIZE=300',base+'.chk',base+'.lrat'],capture_output=True,text=True,timeout=6000)
    except subprocess.TimeoutExpired: raise Bad('proof check ran out of time')
    finally: os.remove(base+'.chk')
    need(p.returncode==0 and p.stdout.strip()=='s VERIFIED UNSAT','proof rejected: '+(p.stderr or p.stdout).strip()[:100])
    return {'formula':hashlib.sha256(own.encode()).hexdigest(),'proof':sha(base+'.lrat'),'bytes':os.path.getsize(base+'.lrat')}
def setup(item,L):
    """graph number, its matrix, cases to exclude, kind"""
    kind,_,k=item.partition(':')
    if kind=='main': k=int(k);A=neighbours(L[k]);return k,A,cases(A,L[k])[0],None
    k=L.index(LAST[kind!='first'][0]);A=neighbours(L[k]);return k,A,cases(A,L[k])[1],item
def work(a):
    """prove one item, splitting when the solver runs out of time (single cases get twice the time). The tree is built here: both halves are always visited"""
    item,L,graphs,cake,cadical,keep,seconds,end=a;d=tempfile.mkdtemp(prefix='c22');t0=time.time();count=[0,0.,0.]
    try:
        k,A,X,last=setup(item,L)
        def visit(a,b,lits):
            left=end-time.time()
            if left<5: return {'open':'out of time'}
            base=f'{d}/{count[0]}';count[0]+=1;t=time.time()
            p=subprocess.run([sys.executable,HERE+'/produce.py','node',graphs,base,cadical,str(min(seconds*(1+(b-a==1)),left)),last or 'main',str(k),str(a),str(b)]+[str(x) for x in lits],stdout=subprocess.PIPE,text=True)
            w=(p.stdout.split() or ['error']);count[1]+=time.time()-t;t=time.time()
            try:
                if w[0]=='proof':
                    try: r=proof(cake,base,text(formula(A,X[a:b],last=last)[0],lits))
                    except Bad as e: return {'open':'REJECTED '+str(e)}
                    count[2]+=time.time()-t
                    if int(r['proof'][:8],16)%150==0 and r['bytes']<2e7:
                        with open(base+'.lrat','rb') as f,gzip.open(f'{keep}/{item.replace(":","_")}_{a}_{b}_{r["proof"][:8]}.lrat.gz','wb') as g: shutil.copyfileobj(f,g)
                    return r
                if w[0]=='FOUND': shutil.copy(base+'.model',f'{keep}/FOUND_{item.replace(":","_")}_{count[0]}.txt');print('FOUND',item,a,b,lits,flush=True);return {'open':'FOUND'}
                if w[0]!='timeout': return {'open':'producer: '+' '.join(w)}
            finally:
                for e in ('cnf','lrat'):
                    if os.path.exists(f'{base}.{e}'): os.remove(f'{base}.{e}')
            if b-a>1: m=(a+b)//2;return {'half':[visit(a,m,lits),visit(m,b,lits)]}
            v=int(w[1]) if b-a==1 else 0
            if v<=0: return {'open':'nothing to split'}
            return {'line':v,'yes':visit(a,b,lits+[v]),'no':visit(a,b,lits+[-v])}
        tree=visit(0,len(X),[]) if X else {'empty':True}
        return {'item':item,'cases':len(X),'tree':tree,'prove_seconds':round(count[1],1),'check_seconds':round(count[2],1),'wall':round(time.time()-t0,1)}
    except Exception as e: return {'item':item,'cases':-1,'tree':{'open':f'{type(e).__name__}: {e}'[:200]},'prove_seconds':0,'check_seconds':0,'wall':0}      # never counts as proved
    finally: shutil.rmtree(d,ignore_errors=True)
def leaves(tree,a,b):
    """number of proofs and their size. Raises Bad unless the recorded proofs cover cases a..b-1 completely"""
    k=set(tree)
    if k=={'formula','proof','bytes'}: need(len(tree['proof'])==64==len(tree['formula']) and tree['bytes']>0,'bad record');return 1,tree['bytes']
    if k=={'half'}: need(b-a>1 and len(tree['half'])==2,'bad split');m=(a+b)//2;x,y=leaves(tree['half'][0],a,m),leaves(tree['half'][1],m,b)
    elif k=={'line','yes','no'}: need(type(tree['line']) is int and tree['line']>0,'bad split');x,y=leaves(tree['yes'],a,b),leaves(tree['no'],a,b)
    else: raise Bad('no proof: '+str(tree)[:80])
    return x[0]+y[0],x[1]+y[1]
def proved(rec):
    try: covered(rec,rec['cases']);return True
    except Bad: return False
def covered(rec,n):
    if n==0: need(rec['tree']=={'empty':True} and rec['cases']==0,'should be empty');return 0,0
    need(rec['cases']==n,'wrong number of cases');return leaves(rec['tree'],0,n)
def argument(R,L,P):
    """R: record of every item. Follow the proof: all ordinary cases, then the first open case, then the second one for every pattern"""
    size=[0,0]
    def take(item,n): need(item in R,f'missing: {item}');x=covered(R[item],n);size[0]+=x[0];size[1]+=x[1]
    still=set()
    for k,l in enumerate(L):
        A=neighbours(l);X,S=cases(A,l)
        try: take(f'main:{k}',len(X))
        except Bad as e: raise Bad(f'graph {k}: {e}')
        for x in S:                                          # facts used by last_rules, for the cases that are open now
            need(all(A[u].bit_count()==3-x[u] for u in range(9)) and -2 not in x,'open case without the exact degrees');still.add((k,(x.count(-1),x.count(1))))
    need(sorted(q for _,q in still)==[(1,0),(3,2)],'open cases are not the two expected ones')
    take('first',1);still={x for x in still if x[1]!=(1,0)}
    need([q for _,q in still]==[(3,2)],'second step needs the first')
    for c in second_counts(P): take('second:%d,%d,%d'%c,1)
    return size
def total(graphs,pats,files):
    info=lists(graphs,pats);print('lists complete:',info,flush=True);L=open(graphs).read().split();H=[sha(graphs),sha(pats)];R={};tools=set();sec=0
    for f in files:
        with gzip.open(f,'rt') as g: S=json.loads(g.readline());rows=[json.loads(l) for l in g]
        need(S['lists']==H,f'{f}: made for other lists');tools.add(tuple(S['tools']))
        for r in rows:
            sec+=r['prove_seconds']+r['check_seconds']
            if r['item'] not in R or not proved(R[r['item']]): R[r['item']]=r          # a later run may finish what an earlier one left open
    need(set(R)<=set(items(graphs,pats)),'unknown item');n,b=argument(R,L,patterns(pats))
    print('items',len(R),'proofs',n,'proof bytes',b,'hours',round(sec/3600,1),'tools',sorted(tools));return True
if __name__=='__main__':
    mode,graphs,pats=sys.argv[1:4]
    try:
        if mode=='lists': print('lists complete:',lists(graphs,pats));sys.exit(0)
        if mode=='total': total(graphs,pats,sys.argv[4:]);print('every case verified: True');sys.exit(0)
    except Bad as e: print('every case verified: False |',e);sys.exit(3)
    need(mode=='shard','unknown mode');cake,m,n,out,cadical,keep,jobs,seconds,minutes=sys.argv[4:13];m,n=int(m),int(n);t=time.time();end=t+60*float(minutes)
    I=items(graphs,pats);W=(sys.argv[13:] or I)[m::n];need(set(W)<=set(I),'unknown item');L=open(graphs).read().split();os.makedirs(keep,exist_ok=True);rows=[];bad=0
    with Pool(int(jobs)) as pool:
        for r in pool.imap_unordered(work,[(i,L,graphs,cake,cadical,keep,float(seconds),end) for i in W]):
            rows.append(r)
            if not proved(r): bad+=1;print('NOT PROVED',r['item'],str(r['tree'])[:200],flush=True)
            if len(rows)%100==0: print(len(rows),'of',len(W),round(time.time()-t),'s',flush=True)
    with gzip.open(out,'wt') as f:
        f.write(json.dumps({'shard':m,'shards':n,'lists':[sha(graphs),sha(pats)],'tools':[sha(cadical),sha(cake)],'wall':round(time.time()-t)})+'\n')
        for r in sorted(rows,key=lambda r:I.index(r['item'])): f.write(json.dumps(r,separators=(',',':'))+'\n')
    print('items',len(rows),'proved',len(rows)-bad);sys.exit(3 if bad else 0)
