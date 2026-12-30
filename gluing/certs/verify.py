"""Independent checker for the gluing certificates. Standard library only; shares no code with the producer or with glue.py.
python verify.py dir   LISTS CAKE_LPR DIR OUT  (r,i,j ... | all)       check certificates that are already in DIR
python verify.py shard LISTS CAKE_LPR M N OUT CADICAL KEEPDIR JOBS     ask produce.py for each pair of the shard, check, delete
python verify.py total LISTS OUT...                                    all shards together: every pair exactly once?
The clauses given to the proof checker are always rebuilt here from the wheel or twin pair, never copied from the certificate."""
import sys,os,json,gzip,hashlib,shutil,subprocess,tempfile,time
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__));WANT={7:345,8:24921,9:133177,10:47010,11:359}
class Bad(Exception): pass
def need(ok,why):
    if not ok: raise Bad(why)
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def graphs(path,n):
    """each line: n numbers, bit y of number x = line xy present. Returns sets of lines"""
    out=[]
    for l in open(path):
        m=[int(t) for t in l.split()];need(len(m)==n,f'{path}: wrong size')
        g={(x,y) for x in range(n) for y in range(n) if m[x]>>y&1}
        need(all(v>>n==0 for v in m) and all(x!=y and (y,x) in g for x,y in g),f'{path}: not a graph');out.append(g)
    return out
def everything(lists):
    """the graphs and all pairs (r,i,j) that need a certificate: red + blue lines >= 171 - 3rb/2"""
    G={(c,n):graphs(f'{lists}/{c}{n}.txt',n) for r in WANT for c,n in (('R',r),('B',19-r))};P=[]
    for r in WANT:
        b=19-r;q=[(i,j) for i,x in enumerate(G['R',r]) for j,y in enumerate(G['B',b]) if len(x)+len(y)>=342-3*r*b]
        need(len(q)==WANT[r],f'{len(q)} pairs with {r} red, expected {WANT[r]}');P+=[(r,i,j) for i,j in q]
    return G,P
def ints(s):
    try: return [int(t) for t in s.split()]
    except ValueError: raise Bad('not a number: '+s[:40])
def formula(path,r,i,j,R,B):
    """read a certificate, check every line, return the clauses (rebuilt), and the numbers of ordering blocks and wheels.
    Points: 0; its red neighbours 1..r; its blue neighbours r+1..19. Unknown line (x,y), x<=r<y: variable (x-1)b+(y-r), true = blue."""
    b=19-r;lines=open(path).read().split('\n')
    need(lines[0]==f'pair {r} {i} {j}','wrong heading');need(len(lines)>=3 and lines[-1]=='','unfinished file')
    side=lambda p:0 if p==0 else 1 if p<=r else 2
    def colour(x,y):                                   # 'r', 'b' or the variable number
        if x>y: x,y=y,x
        a,c=side(x),side(y)
        if a==0: return 'r' if c==1 else 'b'
        if a!=c: return (x-1)*b+(y-r)
        if a==1: return 'r' if (x-1,y-1) in R else 'b'
        return 'b' if (x-r-1,y-r-1) in B else 'r'
    out=[];top=r*b;no=nw=0;used=set()
    for l in lines[1:-2]:
        head,_,tail=l.partition(' : ');w=head.split()
        if w[:1]==['wheel']:
            need(len(w)>2 and w[1] in ('r','b'),'bad wheel line');pts=ints(' '.join(w[2:]));L=6 if w[1]=='r' else 7
            need(len(pts)==L+1 and len(set(pts))==L+1 and all(0<=p<=19 for p in pts),'not a hub and a ring of the right length')
            hub,ring=pts[0],pts[1:];c=set()
            for x,y in [(hub,p) for p in ring]+[(ring[t],ring[(t+1)%L]) for t in range(L)]:
                k=colour(x,y)
                if isinstance(k,int): c.add(k if w[1]=='r' else -k)     # not all red: some line blue (true); and the reverse
                else: need(k==w[1],f'line {x}-{y} of a wheel has the other colour')
            need(c,'wheel without unknown lines');t=ints(tail)
            need(t[-1:]==[0] and len(t)==len(c)+1 and set(t[:-1])==c,'wheel clause does not match its wheel');out.append(sorted(c));nw+=1
        elif w[:1]==['order']:
            need(len(w)==4 and w[1] in ('R','B'),'bad order line');x,y=ints(' '.join(w[2:]));g,n=(R,r) if w[1]=='R' else (B,b)
            need(0<=x<y<n,'twins out of range or in the wrong order');need((w[1],x,y) not in used,'twins listed twice');used.add((w[1],x,y))
            need(all(((x,z) in g)==((y,z) in g) for z in range(n) if z not in (x,y)),f'{w[1]} {x} {y} are not twins')
            # row x <= row y (or column), read in the same fixed order, 0 before 1. New variable after each step: "equal so far"
            pairs=[(x*b+t+1,y*b+t+1) for t in range(b)] if w[1]=='R' else [(t*b+x+1,t*b+y+1) for t in range(r)]
            block=[];eq=[]
            for u,v in pairs: top+=1;block+=[eq+[-u,v],eq+[u,v,top],eq+[-u,-v,top]];eq=[-top]
            need(ints(tail)==[z for c in block for z in c+[0]],'ordering clauses do not match the allowed ordering');out+=block;no+=1
        else: raise Bad('unknown line: '+l[:40])
    need(lines[-2]==f'end {no} {nw}','missing or wrong last line');return top,out,no,nw
def check(cake,d,key,R,B):
    r,i,j=key;base=f'{d}/{r}_{i}_{j}';need(os.path.isfile(base+'.cert'),'no certificate')
    top,cl,no,nw=formula(base+'.cert',r,i,j,R,B);need(os.path.isfile(base+'.lrat'),'no proof')
    with open(base+'.chk','w') as f: f.write(f'p cnf {top} {len(cl)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in cl))
    try: p=subprocess.run([cake,'--CML_HEAP_SIZE=1500','--CML_STACK_SIZE=200',base+'.chk',base+'.lrat'],capture_output=True,text=True,timeout=6000)
    except subprocess.TimeoutExpired: raise Bad('proof check ran out of time')
    finally: os.remove(base+'.chk')
    need(p.returncode==0 and p.stdout.strip()=='s VERIFIED UNSAT','proof rejected: '+(p.stderr or p.stdout).strip()[:120])
    return {'ordering':no,'wheels':nw,'cert_bytes':os.path.getsize(base+'.cert'),'proof_bytes':os.path.getsize(base+'.lrat'),'cert_sha256':sha(base+'.cert'),'proof_sha256':sha(base+'.lrat')}
def attempt(cake,d,key):
    r,i,j=key;t=time.time()
    try: z={'pair':key,'ok':True,**check(cake,d,key,G['R',r][i],G['B',19-r][j])}
    except Bad as e: z={'pair':key,'ok':False,'why':str(e)}
    z['check_seconds']=round(time.time()-t,3);return z
def chunk(a):
    cake,lists,cadical,keep,keys=a;d=tempfile.mkdtemp(prefix='cert');t=time.time()
    try:
        p=subprocess.run([sys.executable,HERE+'/produce.py',lists,d,cadical]+[','.join(map(str,k)) for k in keys],stdout=subprocess.PIPE,text=True)
        took={tuple(map(int,l.split()[:3])):l.split(None,3)[3] for l in p.stdout.splitlines()};z=[]
        for k in keys:
            x=attempt(cake,d,k);x['producer']=took.get(k,'no answer');z.append(x)
            if x['ok'] and int(x['cert_sha256'][:8],16)%2000==0:            # about 100 of 205812 pairs are kept whole
                for e in ('.cert','.lrat'):
                    with open(f'{d}/{k[0]}_{k[1]}_{k[2]}{e}','rb') as f,gzip.open(f'{keep}/{k[0]}_{k[1]}_{k[2]}{e}.gz','wb') as g: shutil.copyfileobj(f,g)
        return z
    finally: shutil.rmtree(d,ignore_errors=True)
def lists_hash(lists): return {f:sha(f'{lists}/{f}') for f in sorted(os.listdir(lists)) if f.endswith('.txt')}
def finish(rec,out,expected,lists,extra):
    good=sum(x['ok'] for x in rec);bad=[x for x in rec if not x['ok']]
    S={**extra,'expected':expected,'verified':good,'rejected':len(bad),'lists_sha256':lists_hash(lists),
       'proof_bytes':sum(x.get('proof_bytes',0) for x in rec),'cert_bytes':sum(x.get('cert_bytes',0) for x in rec),'check_seconds':round(sum(x['check_seconds'] for x in rec),1)}
    with gzip.open(out,'wt') as f:
        f.write(json.dumps(S)+'\n')
        for x in sorted(rec,key=lambda x:x['pair']): f.write(json.dumps(x)+'\n')
    for x in bad[:20]: print('REJECTED',x['pair'],x['why'],x.get('producer',''))
    print('expected',expected,'verified',good,'rejected',len(bad),'proof bytes',S['proof_bytes']);return 0 if good==expected and not bad else 3
if __name__=='__main__':
    mode,lists=sys.argv[1:3]
    if mode=='total':
        _,P=everything(lists);H=lists_hash(lists);ok=True;seen=[];size=0
        for f in sys.argv[3:]:
            with gzip.open(f,'rt') as g: S=json.loads(g.readline());rec=[json.loads(l) for l in g]
            ok&=S['lists_sha256']==H and all(x['ok'] is True for x in rec);seen+=[tuple(x['pair']) for x in rec];size+=S['proof_bytes']
        ok=ok and len(seen)==len(set(seen)) and set(seen)==set(P)
        print('records',len(seen),'pairs needed',len(P),'missing',len(set(P)-set(seen)),'proof bytes',size,'| every pair verified:',ok);sys.exit(0 if ok else 3)
    G,P=everything(lists);cake=sys.argv[3]
    if mode=='dir':
        d,out=sys.argv[4:6];K=P if sys.argv[6]=='all' else [tuple(map(int,a.split(','))) for a in sys.argv[6:]]
        need(set(K)<=set(P),'not a pair of the list');sys.exit(finish([attempt(cake,d,k) for k in K],out,len(K),lists,{}))
    m,n=int(sys.argv[4]),int(sys.argv[5]);out,cadical,keep,jobs=sys.argv[6:10];K=P[m::n];os.makedirs(keep,exist_ok=True);t=time.time()
    if len(sys.argv)>10: K=K[:int(sys.argv[10])]          # only for trying things out; 'total' then reports the missing pairs
    with Pool(int(jobs)) as pool: rec=[x for z in pool.imap_unordered(chunk,[(cake,lists,cadical,keep,K[a:a+20]) for a in range(0,len(K),20)]) for x in z]
    sys.exit(finish(rec,out,len(P[m::n]),lists,{'shard':m,'shards':n,'wall_seconds':round(time.time()-t),'cadical_sha256':sha(cadical),'cake_lpr_sha256':sha(cake)}))
