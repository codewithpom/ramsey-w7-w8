"""Glue every pair. python run.py SHARD SHARDS OUT [red sizes...]   Only an explicit False from the solver counts as impossible."""
import sys,json
from multiprocessing import Pool
from glue import load,E,glue
need={7:45,8:39,9:36,10:36,11:39}
def pairs(rs):
    for r in rs:
        R,B=load(f'lists/R{r}.txt'),load(f'lists/B{19-r}.txt')
        for i,x in enumerate(R):
            for j,y in enumerate(B):
                if E(x)+E(y)>=need[r]: yield r,i,j,x,y
def job(p):
    r,i,j,x,y=p;q,t,k,A=glue(x,y,900);return r,i,j,q,round(t,2),A
if __name__=='__main__':
    m,n,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];rs=list(map(int,sys.argv[4:])) or [7,8,9,10,11]
    P=[p for c,p in enumerate(pairs(rs)) if c%n==m];S={'shard':m,'shards':n,'sizes':rs,'given':len(P),'impossible':{},'other':[],'slowest':0}
    with Pool() as pool:
        for r,i,j,q,t,A in pool.imap_unordered(job,P,16):
            S['slowest']=max(S['slowest'],t)
            if q=='impossible': S['impossible'][str(r)]=S['impossible'].get(str(r),0)+1
            else: S['other'].append([r,i,j,q,A]);print(r,i,j,q,flush=True)
    json.dump(S,open(out,'w'));print({k:v for k,v in S.items() if k!='other'},'not settled or found:',len(S['other']))
