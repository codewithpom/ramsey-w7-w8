// All graphs on n points without a cycle of length exactly K and with at least t(n) edges, for the thresholds needed; built by adding one point.
// If G has n points and e edges, some point has degree <= 2e/n, so G minus that point has >= e - floor(2e/n) edges.
#include <bits/stdc++.h>
typedef std::set<std::vector<unsigned>> KSet; // adjacency rows, canonical
#define set nset
#include <nauty/nauty.h>
using namespace std; typedef unsigned U; int K;
static bool cyc(const vector<U>&a,int s,int cur,U av,int left){ if(left==1) return a[cur]>>s&1; U m=a[cur]&av;while(m){int x=__builtin_ctz(m);m&=m-1;if(cyc(a,s,x,av&~(1u<<x),left-1))return true;}return false;}
static DEFAULTOPTIONS_GRAPH(opt);
vector<U> canon(const vector<U>&a){int n=a.size();static graph g[32],h[32];static int lab[32],ptn[32],orb[32];statsblk st;EMPTYGRAPH(g,1,n);for(int i=0;i<n;i++)for(int j=0;j<i;j++)if(a[i]>>j&1)ADDONEEDGE(g,i,j,1);opt.getcanon=TRUE;densenauty(g,lab,ptn,orb,&opt,&st,1,n,h);vector<U> r(n);for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(ISELEMENT(GRAPHROW(h,i,1),j))r[i]|=1u<<j;return r;}
int main(int c,char**v){K=atoi(v[1]);int N=atoi(v[2]),T=atoi(v[3]);vector<int> t(N+1);t[N]=T;for(int n=N;n>1;n--){int best=1e9;for(int e=t[n];e<=n*(n-1)/2;e++)best=min(best,e-2*e/n);t[n-1]=max(0,best);}
 KSet cur;cur.insert(vector<U>(1,0));for(int n=2;n<=N;n++){KSet nx;for(auto&a:cur){int e=0;for(U x:a)e+=__builtin_popcount(x);e/=2;vector<U> b=a;b.push_back(0);
   for(U s=0;s<(1u<<(n-1));s++){int d=__builtin_popcount(s);if(e+d<t[n]||d>2*(e+d)/n)continue;b=a;b.push_back(s);for(int i=0;i<n-1;i++)if(s>>i&1)b[i]|=1u<<(n-1);
     if(n>=K&&cyc(b,n-1,n-1,(1u<<(n-1))-1,K))continue;nx.insert(canon(b));}}
  cur.swap(nx);map<int,long>H;for(auto&a:cur){int e=0;for(U x:a)e+=__builtin_popcount(x);H[e/2]++;}fprintf(stderr,"C%d-free n=%d edges>=%d: %zu graphs, max %d\n",K,n,t[n],cur.size(),H.empty()?-1:H.rbegin()->first);if(cur.empty())break;}
 for(auto&a:cur){for(U x:a)printf("%u ",x);puts("");}}
