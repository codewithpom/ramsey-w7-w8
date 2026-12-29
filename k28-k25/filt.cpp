// All connected loopless cubic multigraphs C(n), n<=20, and the n=22 ones that contain a double edge,
// filtered by: det(21I-4N) is a square modulo many primes. Simple graphs come from nauty-geng.
#include <bits/stdc++.h>
typedef std::set<std::vector<unsigned char>> KSet;
#define set nset
#include <nauty/nauty.h>
using namespace std; typedef unsigned long long L; typedef array<unsigned char,66> Dummy;
struct G{int n;vector<array<unsigned char,3>> e;}; // u<v,mult
typedef vector<unsigned char> Key;
static vector<int> PR;static vector<vector<signed char>> LG;
void primes(int lo,int cnt){for(int p=lo;(int)PR.size()<cnt;p++){bool ok=p>2;for(int d=2;d*d<=p;d++)if(p%d==0){ok=false;break;}if(!ok)continue;PR.push_back(p);vector<signed char>l(p,-1);l[0]=0;for(L x=1;x<(L)p;x++)l[x*x%p]=1;LG.push_back(l);}}
static int inv(int a,int p){int r=1,e=p-2;long b=a;while(e){if(e&1)r=r*b%p;b=b*b%p;e>>=1;}return r;}
int detmod(const signed char N[24][24],int n,int p){alignas(32) float a[24][24];float fp=p,ip=1.0f/p;for(int i=0;i<n;i++)for(int j=0;j<24;j++){int x=j<n?(i==j?21:0)-4*N[i][j]:0;x%=p;if(x<0)x+=p;a[i][j]=x;}
 long d=1;for(int k=0;k<n;k++){int q=k;while(q<n&&a[q][k]==0)q++;if(q==n)return 0;if(q!=k){for(int j=0;j<24;j++)swap(a[q][j],a[k][j]);d=p-d;}int pv=(int)a[k][k];d=d*pv%p;int iv=inv(pv,p);
  for(int i=k+1;i<n;i++){if(a[i][k]==0)continue;int m=(long)a[i][k]*iv%p;float f=p-m;for(int j=0;j<24;j++){float t=a[i][j]+f*a[k][j];t-=fp*floorf(t*ip);if(t>=fp)t-=fp;if(t<0)t+=fp;a[i][j]=t;}}}
 return d%p;}
bool sq(const signed char N[24][24],int n){for(size_t i=0;i<PR.size();i++)if(LG[i][detmod(N,n,PR[i])]<0)return false;return true;}

void out(const signed char N[24][24],int n){printf("%d ",n);for(int i=0;i<n;i++)for(int j=0;j<i;j++)putchar('0'+N[i][j]);putchar('\n');fflush(stdout);}
int main(int c,char**v){primes(1500,40);signed char N[24][24];long t=0,q=0;
 if(c>1){int n=atoi(v[1]);FILE*f=fopen(("C"+to_string(n)+".bin").c_str(),"rb");vector<unsigned char>k(3*n);while(fread(k.data(),1,3*n,f)==(size_t)3*n){memset(N,0,sizeof N);for(int i=0;i<3*n;i+=2){N[k[i]][k[i+1]]++;N[k[i+1]][k[i]]++;}t++;if(sq(N,n)){q++;out(N,n);}}}
 else{char b[256];while(fgets(b,256,stdin)){int n=b[0]-63,k=0;memset(N,0,sizeof N);for(int j=1;j<n;j++)for(int i=0;i<j;i++,k++)if((b[1+k/6]-63)>>(5-k%6)&1)N[i][j]=N[j][i]=1;t++;if(sq(N,n)){q++;out(N,n);}}}
 fprintf(stderr,"DONE tested %ld pass %ld\n",t,q);}
