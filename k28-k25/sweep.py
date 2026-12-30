"""Test every neighbourhood graph K, split by offsets (cube.py). python sweep.py SHARD SHARDS OUT SECONDS_PER_PART TOTAL_MINUTES
Neighbourhoods already impossible in sweep-results/ are skipped. Only an explicit False from the solver counts as impossible; everything else is listed as open and can be run again."""
import sys,json,time,random,glob
from multiprocessing import Pool
from nbs import graphs
from cube import split
def job(a):
    i,l,K,lim,end=a
    if time.time()>end: return i,l,'not started',0,[]
    t=time.time();R=split(K,lim,end=min(end,t+2400));left=[[list(x),{True:'FOUND',None:'open'}[r],s] for x,r,s in R if r is not False]
    return i,l,'FOUND' if any(z[1]=='FOUND' for z in left) else 'open' if left else 'impossible',round(time.time()-t,1),left
if __name__=='__main__':
    m,n=int(sys.argv[1]),int(sys.argv[2]);G=graphs();done={r[1] for f in glob.glob('sweep-results/*.json') for r in json.load(open(f))['rows'] if r[2]=='impossible'};O=[i for i in range(len(G)) if G[i][0] not in done];print('already done',len(done));random.Random(22).shuffle(O);end=time.time()+60*float(sys.argv[5])
    J=[(i,*G[i],float(sys.argv[4]),end) for i in O[m::n]];D={'shard':m,'shards':n,'all':len(G),'rows':[]}
    with Pool() as p:
        for r in p.imap_unordered(job,J):
            D['rows'].append(r)
            if r[2]=='FOUND': print(r,flush=True)
            if len(D['rows'])%50==0: json.dump(D,open(sys.argv[3],'w'));print(len(D['rows']),'of',len(J),flush=True)
    json.dump(D,open(sys.argv[3],'w'));print({q:sum(r[2]==q for r in D['rows']) for q in ('impossible','open','not started','FOUND')},'seconds',round(sum(r[3] for r in D['rows'])))
