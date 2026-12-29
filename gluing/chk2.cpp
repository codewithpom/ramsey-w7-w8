// independent recount in C++ straight from geng's graph6 output: no 'K'-ring, then no hub + 'L'-ring in the complement
#include <bits/stdc++.h>
using namespace std;int K,L,n;
bool go(const vector<int>&a,int S,int s,int x,int u,int k,int len){if(k==len)return a[x]>>s&1;for(int y=s+1;y<n;y++)if((a[x]&S&~u)>>y&1)if(go(a,S,s,y,u|1<<y,k+1,len))return true;return false;}
bool ring(const vector<int>&a,int S,int len){for(int s=0;s<n;s++)if(S>>s&1)if(go(a,S,s,s,1<<s,1,len))return true;return false;}
int main(int c,char**v){K=atoi(v[1]);L=atoi(v[2]);string l;long c1=0,c2=0;while(getline(cin,l)){n=l[0]-63;vector<int>a(n),b(n);int k=0;for(int j=0;j<n;j++)for(int i=0;i<j;i++,k++)if((l[1+k/6]-63)>>(5-k%6)&1)a[i]|=1<<j,a[j]|=1<<i;int V=(1<<n)-1;if(ring(a,V,K))continue;c1++;bool bad=false;for(int i=0;i<n;i++)b[i]=V&~a[i]&~(1<<i);for(int h=0;h<n&&!bad;h++)bad=ring(b,b[h],L);if(!bad)c2++;}
 printf("n %d ring-free %ld also wheel-free %ld\n",n,c1,c2);}
