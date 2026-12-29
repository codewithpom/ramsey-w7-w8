import sys,json
from collections import Counter
want={'7':345,'8':24921,'9':133177,'10':47010,'11':359};L=[json.load(open(f)) for f in sys.argv[1:]];n=L[0]['shards']
C=Counter();O=[]
for s in L: C.update(s['impossible']);O+=s['other']
ok=sorted(s['shard'] for s in L)==list(range(n)) and dict(C)==want and not O
print(dict(C),'other:',O[:20],'| every pair impossible:',ok);sys.exit(0 if ok else 3)
