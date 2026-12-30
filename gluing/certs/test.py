"""Does verify.py reject bad certificates? python test.py LISTS CAKE_LPR CADICAL   (exit code 0 only if every test behaves)"""
import sys,os,re,json,gzip,shutil,subprocess,tempfile,random,itertools
import verify as v, produce
lists,cake,cadical=sys.argv[1:4];here=os.path.dirname(os.path.abspath(__file__));bad=0
G,P=v.everything(lists);key=next(k for k in P if k[0]==9 and len(produce.twins(produce.load(f'{lists}/R9.txt')[k[1]]))>1);other=P[5]
r,i,j=key;b=19-r;d0=tempfile.mkdtemp();name=f'{r}_{i}_{j}'
subprocess.run([sys.executable,here+'/produce.py',lists,d0,cadical]+[','.join(map(str,k)) for k in (key,other)],check=True,stdout=subprocess.DEVNULL)
R,B=G['R',r][i],G['B',b][j];good=open(f'{d0}/{name}.cert').read().split('\n')
def expect(what,ok,why):
    global bad
    fine=ok if what=='accept' else not ok;bad+=not fine;print('pass' if fine else 'WRONG',what,'|',why)
def case(label,change,what='reject',reason=''):
    d=tempfile.mkdtemp();shutil.copytree(d0,d,dirs_exist_ok=True);change(d);v.G=G;x=v.attempt(cake,d,key);shutil.rmtree(d)
    expect(what,x['ok'] if what=='accept' else x['ok'] or reason not in x['why'],label+': '+x.get('why','verified'))
def edit(f):
    def g(d):
        L=good[:];f(L);open(f'{d}/{name}.cert','w').write('\n'.join(L))
    return g
W=[t for t,l in enumerate(good) if l.startswith('wheel')];w0=W[len(W)//2]
def parts(l): h,t=l.split(' : ');return h.split(),t.split()
def colour(x,y):
    if x>y: x,y=y,x
    if x==0: return 'r' if y<=r else 'b'
    if x<=r<y: return (x-1)*b+y-r
    return ('r' if (x-1,y-1) in R else 'b') if y<=r else 'b' if (x-r-1,y-r-1) in B else 'r'
def clause(col,p): 
    e=[(p[0],x) for x in p[1:]]+list(zip(p[1:],p[2:]+p[1:2]));k=[colour(*q) for q in e]
    return all(isinstance(x,int) or x==col for x in k),[str(x if col=='r' else -x) for x in k if isinstance(x,int)]+['0']
def wheel(col,p): return f"wheel {col} "+' '.join(map(str,p))+' : '+' '.join(clause(col,p)[1])
def wrongpoint(fix):
    def f(L):
        h,t=parts(L[w0]);p=list(map(int,h[2:]))
        for a,x in itertools.product(range(1,len(p)),range(20)):       # a point that makes some line the wrong colour
            q=p[:a]+[x]+p[a+1:]
            if x not in p and not clause(h[1],q)[0]: L[w0]=wheel(h[1],q) if fix else ' '.join(h[:2]+list(map(str,q)))+' : '+' '.join(t);return
        raise SystemExit('no example')
    return f
def drop(L): h,t=parts(L[w0]);L[w0]=' '.join(h)+' : '+' '.join(t[1:])
def flip(L): h,t=parts(L[w0]);t[0]=str(-int(t[0]));L[w0]=' '.join(h)+' : '+' '.join(t)
def recolour(L): h,t=parts(L[w0]);h[1]='b' if h[1]=='r' else 'r';L[w0]=' '.join(h)+' : '+' '.join(t)
def repeat(L): h,t=parts(L[w0]);h[-1]=h[3];L[w0]=' '.join(h)+' : '+' '.join(t)
n_order=sum(l.startswith('order') for l in good);top=r*b+sum(len(parts(l)[1])and (b if l[6]=='R' else r) for l in good if l.startswith('order'))
def block(side,x,y,top):
    pr=[(x*b+t+1,y*b+t+1) for t in range(b)] if side=='R' else [(t*b+x+1,t*b+y+1) for t in range(r)];o=[];e=[]
    for u,w in pr: top+=1;o+=[e+[-u,w,0],e+[u,w,top,0],e+[-u,-w,top,0]];e=[-top]
    return f'order {side} {x} {y} : '+' '.join(str(z) for c in o for z in c)
def nottwins(L):
    x,y=next((x,y) for x in range(r) for y in range(x+1,r) if any(((x,z) in R)!=((y,z) in R) for z in range(r) if z not in (x,y)))
    L.insert(1+n_order,block('R',x,y,top));L[-2]=f'end {n_order+1} {len(W)}'
def backwards(L):
    h,t=parts(L[1]);f=lambda s:s;x,y=int(h[2]),int(h[3]);L[1]=block(h[1],y,x,r*b)
def hidden(L):                                         # right heading, clauses of the opposite order
    h,t=parts(L[1]);x,y=int(h[2]),int(h[3]);L[1]=f'order {h[1]} {x} {y} : '+block(h[1],y,x,r*b).split(' : ')[1]
def cut(d):
    p=f'{d}/{name}.lrat';s=open(p,'rb').read();open(p,'wb').write(s[:len(s)//2])
def fewer(L): del L[w0:-2];L[-2]=L[-2].rsplit(' ',1)[0]+f' {sum(l.startswith("wheel") for l in L)}'
case('untouched certificate',lambda d:None,'accept')
case('wheel with a wrong point, old clause',edit(wrongpoint(0)),reason='other colour')
case('wheel with a wrong point, clause made to fit',edit(wrongpoint(1)),reason='other colour')
case('wheel clause with a literal left out',edit(drop),reason='does not match')
case('wheel clause with a sign changed',edit(flip),reason='does not match')
case('wheel given the other colour',edit(recolour))
case('wheel using a point twice',edit(repeat),reason='not a hub')
case('ordering of two points that are not twins, well formed',edit(nottwins),reason='are not twins')
case('ordering heading reversed',edit(backwards),reason='wrong order')
case('ordering clauses reversed under a good heading',edit(hidden),reason='allowed ordering')
case('certificate cut short',edit(lambda L:L.__delitem__(slice(w0,None))))
case('half of the wheels removed',edit(fewer),reason='proof rejected')
case('proof cut in half',cut,reason='proof rejected')
case('empty proof',lambda d:open(f'{d}/{name}.lrat','w').close(),reason='proof rejected')
case('proof of another pair',lambda d:shutil.copy(f'{d}/%d_%d_%d.lrat'%other,f'{d}/{name}.lrat'),reason='proof rejected')
case('certificate of another pair',lambda d:shutil.copy(f'{d}/%d_%d_%d.cert'%other,f'{d}/{name}.cert'),reason='wrong heading')
case('missing pair',lambda d:os.remove(f'{d}/{name}.cert'),reason='no certificate')
case('missing proof',lambda d:os.remove(f'{d}/{name}.lrat'),reason='no proof')
# coverage of the whole list, with made-up records
def total(keys,ok=True):
    f=d0+'/t.gz'
    with gzip.open(f,'wt') as g:
        g.write(json.dumps({'lists_sha256':v.lists_hash(lists),'proof_bytes':0})+'\n')
        for n,k in enumerate(keys): g.write(json.dumps({'pair':k,'ok':ok or n!=7})+'\n')
    return subprocess.run([sys.executable,here+'/verify.py','total',lists,f],stdout=subprocess.DEVNULL).returncode==0
expect('accept',total(P),'total: all pairs');expect('reject',total(P[:-1]),'total: one pair missing');expect('reject',total(P[:-1]+P[:1]),'total: one pair missing, another twice')
expect('reject',total(P,False),'total: one pair not verified')
# ordering clauses never exclude an allowed ordering, and always exclude the opposite
h,t=parts(good[1]);cl=[list(map(int,c.split())) for c in ' '.join(t).split(' 0')[:-1]];x,y=int(h[2]),int(h[3]);m=b if h[1]=='R' else r;ok=True;rnd=random.Random(1)
for _ in range(20000):
    p=[rnd.random()<.5 for _ in range(m)];q=p[:];
    for z in range(rnd.randrange(m+1),m): q[z]=rnd.random()<.5
    val={}
    for z in range(m):
        u,w=(x*b+z+1,y*b+z+1) if h[1]=='R' else (z*b+x+1,z*b+y+1);val[u],val[w],val[r*b+z+1]=p[z],q[z],p[:z+1]==q[:z+1]
    ok&=all(any(val[abs(l)]==(l>0) for l in c) for c in cl)==(p<=q)
expect('accept',ok,'ordering clauses hold exactly when row <= row (20000 random rows)')
# a colourable case must not yield a certificate: the 19-point colouring cut at each point
A=[l.replace(' ','').strip() for l in open(here+'/../../witness19.txt') if l.strip()[:1] in ('-','0','1')];n=len(A);f=0
for c in range(n):
    s=[[x for x in range(n) if x!=c and A[c][x]==k] for k in '01'];g=[[sum(1<<t for t,y in enumerate(S) if y!=x and A[x][y]==k) for x in S] for S,k in zip(s,'01')]
    f+=produce.find(g[0],g[1],100)[0]=='FOUND'
expect('accept',f==n,f'19-point colouring found again from {f} of {n} points')
shutil.rmtree(d0);print('wrong results:',bad);sys.exit(bad>0)
