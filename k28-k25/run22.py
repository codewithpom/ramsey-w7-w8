"""Full second check. python run22.py SHARD SHARDS OUT SECONDS_PER_CASE TOTAL_MINUTES      python run22.py total FILES...
Only an explicit False counts as impossible. Every neighbourhood and every offset case is listed once."""
import sys,json,time,random
from multiprocessing import Pool
import second22 as s
def job(a):
    i,l,E,lim,end=a;d=[sum(u in p for p in E) for u in range(9)];X=s.orbit_reps(E,s.cases(d));t=time.time();left=[]
    for x in X:
        r=None if time.time()>end else s.decide(E,x,min(lim,max(1,end-time.time())),name='glucose42')
        if r is not False: left.append([list(x),'FOUND' if r else 'open'])
    return i,l,len(X),round(time.time()-t,1),left
if __name__=='__main__':
    if sys.argv[1]=='total':
        L=[json.load(open(f)) for f in sys.argv[2:]];R=[r for q in L for r in q['rows']];n=len(s.neighbourhoods());O=[r for r in R if r[4]]
        ok=len(R)==n==len({r[0] for r in R}) and not O
        print('neighbourhoods',len(R),'of',n,'offset cases',sum(r[2] for r in R),'hours',round(sum(r[3] for r in R)/3600,1),'slowest',max(r[3] for r in R))
        print('found:',[r[:2] for r in O if any(z[1]=='FOUND' for z in r[4])],'still open:',len(O),'| every case impossible:',ok);sys.exit(0 if ok else 3)
    m,n=int(sys.argv[1]),int(sys.argv[2]);H=s.neighbourhoods();O=list(range(len(H)));random.Random(7).shuffle(O);end=time.time()+60*float(sys.argv[5]);J=[(i,*H[i],float(sys.argv[4]),end) for i in O[m::n]];D={'shard':m,'shards':n,'rows':[]}
    with Pool() as p:
        for r in p.imap_unordered(job,J):
            D['rows'].append(r)
            if any(z[1]=='FOUND' for z in r[4]): print('FOUND',r,flush=True)
            if len(D['rows'])%100==0: json.dump(D,open(sys.argv[3],'w'));print(len(D['rows']),'of',len(J),flush=True)
    json.dump(D,open(sys.argv[3],'w'));print('done',len(D['rows']),'not settled',sum(bool(r[4]) for r in D['rows']))
