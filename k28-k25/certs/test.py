"""Does verify.py accept what it should and reject the rest?  python test.py GRAPHS PATTERNS CAKE_LPR CADICAL NEAR_MISS   (exit code 0 only if every test behaves)"""
import sys,os,random,shutil,subprocess,tempfile,itertools as it,copy,time
import verify as v
graphs,pats,cake,cadical,near=sys.argv[1:6];here=os.path.dirname(os.path.abspath(__file__));bad=0
def expect(what,ok,why):
    global bad
    fine=ok==(what=='accept');bad+=not fine;print('pass ' if fine else 'WRONG',what,'|',why,flush=True)
def outcome(f,*a):
    try: f(*a);return True,'verified'
    except v.Bad as e: return False,str(e)
def check(what,label,f,*a,reason=''):
    ok,why=outcome(f,*a);expect(what,ok if what=='accept' else ok or reason not in why,f'{label}: {why[:110]}')
rnd=random.Random(5);L=open(graphs).read().split()
# 1. counting clauses mean what they say: every assignment of up to 6 literals, every limit
ok=True
for n in range(1,7):
    for k in range(n+1):
        for guard in (0,1):
            s=v.Rules();X=[s.fresh('line',i) for i in range(n+guard)];s.no_more_than(k,X[:n],X[n:]);q=v.Rules();[q.fresh('line',i) for i in range(n+guard)];q.exactly(k,X[:n],X[n:])
            for V in it.product((False,True),repeat=n+guard):
                g=any(V[n:]);c=sum(V[:n]);ok&=(not s.value(V))==(g or c<=k);ok&=(not q.value(V))==(g or c==k)
expect('accept',ok,'counting clauses: extension exists as described exactly when the count is right (all assignments up to 6 literals)')
# 2. positive control: the colouring with one bad pair
S=open(near).read().strip();C=[[0]*22 for _ in range(22)];n=0
for j in range(22):
    for i in range(j): C[i][j]=C[j][i]=int(S[n]);n+=1
blue=[sum(r) for r in C];res=[];shuffled=[]
for p in range(22):
    if blue[p]!=9: continue
    B=[w for w in range(22) if C[p][w]];word=lambda w:[C[w][u] for u in reversed(B)];R=sorted((w for w in range(22) if w!=p and not C[p][w]),key=word,reverse=True)
    def known(O):
        off=[9-blue[w] for w in O[:21]];return [bool(C[O[i]][O[j]]) for i in range(21) for j in range(max(9,i+1),21)]+[z for y in off for z in (y==1,y<0,y==-2)]
    O=B+R+[p];A=[sum(C[O[i]][O[j]]<<j for j in range(9)) for i in range(9)];X=v.slack_vectors([a.bit_count() for a in A]);assert tuple(9-blue[w] for w in B) in X
    res.append((v.formula(A,X,blue=5)[0].value(known(O)),v.formula(A,X)[0].value(known(O))))
    if word(R[0])!=word(R[-1]): shuffled.append(v.formula(A,X,blue=5)[0].value(known(B+R[::-1]+[p])))
expect('accept',len(res)==20 and all(not a for a,b in res),f'near-miss colouring satisfies every clause with blue limit 5, seen from {len(res)} points')
expect('reject',any(not b for a,b in res),'near-miss colouring with the real blue limit 4')
expect('reject',any(not x for x in shuffled),'near-miss colouring with its interchangeable points in the wrong order')
# 3. extra rules of the last step against a direct check on random colourings with arbitrary offset labels
agree=True;yes=[0,0]
def direct(C,off,last):
    if last!='first' and [off[:21].count(1),sum(x<0 for x in off[:21]),off[:21].count(-2)]!=list(map(int,last[7:].split(','))): return False
    for u in range(21):
        if off[u]: continue
        N=[w for w in range(22) if C[u][w]];q=(sum(off[w]<0 for w in N),sum(off[w]==1 for w in N))
        if any(off[w]==-2 for w in N) or q not in ([(1,0),(3,2)] if last=='first' else [(3,2)]): return False
        if any(sum(C[u][z] and C[w][z] for z in range(22))<3-off[w] for w in N if w<21): return False
    return True
for trial in range(400):
    k=trial%2;A=v.neighbours(L[L.index(v.LAST[k][0])]);off=[rnd.choice((1,-1)) for _ in range(9)]+[rnd.choice((1,-1,-1,-2)) for _ in range(12)]+[0];u=9+rnd.randrange(12);off[u]=0
    kind=(3,2) if k or rnd.random()<.5 else (1,0);W=[w for w in range(21) if w!=u];rnd.shuffle(W);pick=[w for w in W if off[w]==-1][:kind[0]]+[w for w in W if off[w]==1][:kind[1]]
    if rnd.random()<.2: pick=pick[1:]
    if rnd.random()<.1: pick+=[w for w in W if off[w]==-2][:1]
    dens=rnd.choice((.8,.95,1));C=[[0]*22 for _ in range(22)]
    for i,j in it.combinations(range(22),2): C[i][j]=C[j][i]=int(i<9 if j==21 else A[i]>>j&1 if j<9 else (i+j-u in pick) if u in (i,j) else rnd.random()<dens)
    last='second:%d,%d,%d'%(off[:21].count(1),sum(x<0 for x in off[:21])+(rnd.random()<.1),off[:21].count(-2)) if k else 'first'
    s0=len(v.formula(A,[(0,)*9])[0].clauses);s,_=v.formula(A,[(0,)*9],last=last)
    full=s.clauses;s.clauses=full[s0:];val=[bool(C[i][j]) for i in range(21) for j in range(max(9,i+1),21)]+[z for y in off[:21] for z in (y==1,y<0,y==-2)]
    a=not s.value(val);b=direct(C,off,last);agree&=a==b;yes[k]+=b
expect('accept',agree and all(4<y<200 for y in yes),f'last-step rules agree with a direct check on 400 random colourings (first step: {yes[0]} satisfy them, second: {yes[1]})')
# 4. spoiled files. One easy graph and one last-step item
d0=tempfile.mkdtemp();k=12000;kinds=[('main',k),('second:3,3,0',L.index(v.LAST[1][0]))]
for kind,g in kinds:
    A=v.neighbours(L[g]);X,S=v.cases(A,L[g]);X=X if kind=='main' else S;own=v.text(v.formula(A,X,last=None if kind=='main' else kind)[0]);base=f'{d0}/{kind[:4]}'
    r=subprocess.run([sys.executable,here+'/produce.py','node',graphs,base,cadical,'100',kind,str(g),'0',str(len(X))],capture_output=True,text=True).stdout.strip();assert r=='proof',r
    cnf=open(base+'.cnf').read();lrat=open(base+'.lrat','rb').read();lines=cnf.split('\n');rows=len(lines)-2
    def trial(what,label,c=cnf,p=lrat,o=own,reason=''):
        d=tempfile.mkdtemp()
        if c is not None: open(d+'/x.cnf','w').write(c)
        if p is not None: open(d+'/x.lrat','wb').write(p)
        check(what,f'{kind}: {label}',v.proof,cake,d+'/x',o,reason=reason);shutil.rmtree(d)
    def edit(n,f): q=lines[:];q[n]=f(q[n]);return '\n'.join(q)
    trial('accept','untouched')
    m=rnd.randrange(1000,rows);trial('reject','one sign changed in a clause',edit(m,lambda t:(t[1:] if t[0]=='-' else '-'+t)),reason='line')
    trial('reject','one literal left out of a clause',edit(m,lambda t:t.split(' ',1)[1]),reason='line')
    trial('reject','one clause removed','\n'.join(lines[:m]+lines[m+1:]),reason='line');trial('reject','one clause added',cnf+'1 0\n',reason='must be')
    trial('reject','no formula',None,reason='no formula');trial('reject','no proof',p=None,reason='no proof')
    trial('reject','proof cut in half',p=lrat[:len(lrat)//2],reason='proof rejected');trial('reject','last line of the proof removed',p=lrat[:lrat.rstrip(b'\n').rfind(b'\n')+1],reason='proof rejected');trial('reject','empty proof',p=b'',reason='proof rejected')
    extra=None if kind=='main' else kind
    trial('reject','producer used blue limit 3',v.text(v.formula(A,X,blue=3,last=extra)[0]),reason='line');
    loose=v.text(v.formula(A,X,blue=5,last=extra)[0]);trial('reject','producer used blue limit 5',loose,reason='line');trial('reject','both formulas with blue limit 5, proof made for 4',loose,o=loose,reason='proof rejected')
    if kind=='main':
        trial('reject','producer left out one offset vector',v.text(v.formula(A,X[1:])[0]),reason='line')
        trial('reject','formula restricted by an extra literal that is not recorded',v.text(v.formula(A,X)[0],[5]),reason='line')
    else: trial('reject','producer used another pattern',v.text(v.formula(A,X,last='second:4,4,0')[0]),reason='line')
# 5. a solver that stops early or fails never counts
def fake(code):
    p=f'{d0}/fake{code}';open(p,'w').write(f'#!/bin/sh\nexit {code}\n');os.chmod(p,0o755);return p
for code,why in ((0,'out of time'),(1,'crash'),(10,'colouring found')):
    r=v.work((f'main:{k}',L,graphs,cake,fake(code),d0,5,time.time()+8));check('reject',f'solver ends with code {code} ({why})',v.covered,r,r['cases'])
r=v.work((f'main:{k}',L,graphs,cake,fake(20),d0,5,time.time()+60));check('reject','solver claims success without a proof',v.covered,r,r['cases'],reason='no proof')
# 6. coverage, with made-up records for everything
leaf={'formula':'0'*64,'proof':'0'*64,'bytes':1};I=v.items(graphs,pats);P=v.patterns(pats);memo={}
old=v.cases;v.cases=lambda A,l:memo[l] if l in memo else memo.setdefault(l,old(A,l))
R={i:{'item':i,'cases':1 if i[0]!='m' else len(v.cases(v.neighbours(L[int(i[5:])]),L[int(i[5:])])[0]),'tree':leaf} for i in I}
for r in R.values():
    if r['cases']==0: r['tree']={'empty':True}
def arg(change=None,l=L):
    Q=dict(R)
    if change: change(Q)
    return v.argument(Q,l,P)
def put(i,t,n=None):
    def f(Q): Q[i]={**Q[i],'tree':t,'cases':n if n is not None else Q[i]['cases']}
    return f
big=next(i for i in I if R[i]['cases']>50);check('accept','coverage: complete made-up record',arg);check('accept','coverage: halves and a split line',arg,put(big,{'half':[leaf,{'half':[leaf,{'line':9,'yes':leaf,'no':leaf}]}]}))
for label,f in (('one graph missing',lambda Q:Q.pop(I[500])),('one half of the offset cases missing',put(big,{'half':[leaf]})),('one side of a split line missing',put(big,{'line':9,'yes':leaf})),
    ('one part still open',put(big,{'half':[leaf,{'open':'out of time'}]})),('wrong number of cases',put(big,leaf,3)),('first step of the last part missing',lambda Q:Q.pop('first')),
    ('first step still open',put('first',{'open':'out of time'})),('one pattern of the last step missing',lambda Q:Q.pop(I[5]))): check('reject','coverage: '+label,arg,f)
check('reject','coverage: graph of the last step not in the list',arg,None,[l for l in L if l!=v.LAST[0][0]])
W=v.all_graphs();v.all_graphs=lambda:W
def listed(l,p=None):
    f=d0+'/g.txt';open(f,'w').write('\n'.join(l)+'\n');q=pats
    if p: q=d0+'/p.txt';open(q,'w').write('\n'.join(p)+'\n')
    v.lists(f,q)
check('reject','list: one graph removed',listed,L[:77]+L[78:],reason='1 missing')
A=v.neighbours(L[77]);z=[1,0]+list(range(2,9));t=''.join('1' if A[z[i]]>>z[j]&1 else '0' for i,j in v.PAIRS);check('reject','list: a graph replaced by a renamed copy of another',listed,L[:78]+[t]+L[79:],reason='twice')
check('reject','list: a graph too many',listed,L+['0'*36],reason='1 not needed')
check('reject','list: a pattern outside the limits',listed,L,[l.strip() for l in open(pats)]+[' '.join(['1']*8+['0']*6+['-1']*8)],reason='breaks the limits')
shutil.rmtree(d0);print('wrong results:',bad);sys.exit(bad>0)
