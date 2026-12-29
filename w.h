#include <bits/stdc++.h>
using namespace std; typedef unsigned U;
struct G{int n;U a[2][32];
 void set(int u,int v,int c){a[c][u]|=1u<<v;a[c][v]|=1u<<u;a[!c][u]&=~(1u<<v);a[!c][v]&=~(1u<<u);}
 int col(int u,int v)const{return a[1][u]>>v&1;}};
// cycles of length L inside set S, min vertex start; each counted once via direction halving
static long dfs(const U*a,U av,int cur,int left,U sn){ if(left==1) return __builtin_popcount(a[cur]&av&sn);
 long r=0;U m=a[cur]&av;while(m){int x=__builtin_ctz(m);m&=m-1;r+=dfs(a,av&~(1u<<x),x,left-1,sn);}return r;}
static long cyc(const U*a,U S,int L){long r=0;U rem=S;while(__builtin_popcount(rem)>=L){int s=__builtin_ctz(rem);rem&=rem-1;r+=dfs(a,rem,s,L-1,a[s]);}return r/2;}
