from collections import Counter
need={7:45,8:39,9:36,10:36,11:39}
def H(f): return Counter(sum(bin(int(x)).count('1') for x in l.split())//2 for l in open(f))
tot=0
for r,n in need.items():
    R,B=H(f'lists/R{r}.txt'),H(f'lists/B{19-r}.txt');p=sum(x*y for a,x in R.items() for b,y in B.items() if a+b>=n);tot+=p
    print('red',r,'blue',19-r,'pairs',p)
print('total',tot)
