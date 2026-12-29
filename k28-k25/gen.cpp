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
static DEFAULTOPTIONS_GRAPH(opt);
Key canon(const signed char N[24][24],int n){static graph g[64],h[64];static int lab[64],ptn[64],orb[64];statsblk st;int m=1,N2=2*n;EMPTYGRAPH(g,m,N2);
 for(int i=0;i<n;i++){ADDONEEDGE(g,i,i+n,m);for(int j=0;j<i;j++){if(N[i][j]&1)ADDONEEDGE(g,i,j,m);if(N[i][j]&2)ADDONEEDGE(g,i+n,j+n,m);}}
 for(int i=0;i<N2;i++){lab[i]=i;ptn[i]=1;}ptn[n-1]=0;ptn[N2-1]=0;opt.getcanon=TRUE;opt.defaultptn=FALSE;densenauty(g,lab,ptn,orb,&opt,&st,m,N2,h);
 int q[32];for(int i=0;i<n;i++)for(int j=n;j<N2;j++)if(ISELEMENT(GRAPHROW(h,i,m),j))q[i]=j;
 Key k;for(int i=0;i<n;i++)for(int j=0;j<i;j++){int x=(ISELEMENT(GRAPHROW(h,i,m),j)?1:0)+(ISELEMENT(GRAPHROW(h,q[i],m),q[j])?2:0);for(int c=0;c<x;c++){k.push_back(i);k.push_back(j);}}return k;} // edge list, 3n bytes
void load(const unsigned char*k,int n,signed char N[24][24]){memset(N,0,24*24);for(int i=0;i<3*n;i+=2){N[k[i]][k[i+1]]++;N[k[i+1]][k[i]]++;}}
void out(FILE*f,const signed char N[24][24],int n){fprintf(f,"%d ",n);for(int i=0;i<n;i++)for(int j=0;j<i;j++)fputc('0'+N[i][j],f);fputc('\n',f);}
int main(int c,char**v){primes(1500,40);string geng="nauty-geng -cq -d3 -D3 ";map<int,vector<unsigned char>> C;const int TOP=atoi(v[1]);const long SH=c>2?atol(v[2]):0,OF=c>3?atol(v[3]):1;long parents=0;
 // self-test of detmod
 for(int n=2;n<=TOP;n+=2){KSet S;signed char N[24][24],M[24][24];FILE*f=n==TOP?fopen("pass_multi.txt","w"):nullptr;long tested=0,pass=0;bool last=n==TOP;
  auto take=[&](signed char X[24][24]){if(last){tested++;if(sq(X,n)){pass++;out(f,X,n);}}else S.insert(canon(X,n));};
  if(n==2){memset(N,0,sizeof N);N[0][1]=N[1][0]=3;if(!last)S.insert(canon(N,2));}
  if(n>=4&&!last){FILE*p=popen((geng+to_string(n)+" "+to_string(3*n/2)+":"+to_string(3*n/2)).c_str(),"r");char b[256];while(fgets(b,256,p)){int k=0;memset(N,0,sizeof N);for(int j=1;j<n;j++)for(int i=0;i<j;i++,k++)if((b[1+k/6]-63)>>(5-k%6)&1)N[i][j]=N[j][i]=1;S.insert(canon(N,n));}pclose(p);}
  for(int mode=0;mode<2;mode++){int b=n-(mode?4:2);if(b<2||!C.count(b))continue;auto&V=C[b];for(size_t o=0;o<V.size();o+=3*b){if(last){if((long)(o/(3*b))%OF!=SH)continue;parents++;}load(&V[o],b,N);for(int i=0;i<b;i++)for(int j=0;j<i;j++)if(N[i][j]){memcpy(M,N,sizeof N);M[i][j]--;M[j][i]--;auto E=[&](int x,int y,int w){M[x][y]+=w;M[y][x]+=w;};
     if(!mode){E(i,b,1);E(b,b+1,2);E(b+1,j,1);}else{E(i,b,1);E(j,b,1);E(b,b+1,1);E(b+1,b+2,1);E(b+1,b+3,1);E(b+2,b+3,2);}take(M);}}}
  if(!last){auto&V=C[n];V.reserve(S.size()*3*n);for(auto&k:S)V.insert(V.end(),k.begin(),k.end());fprintf(stderr,"C(%d)=%zu\n",n,S.size());FILE*q=fopen(("C"+to_string(n)+".bin").c_str(),"wb");fwrite(V.data(),1,V.size(),q);fclose(q);}
  else fprintf(stderr,"DONE multi n=%d shard %ld/%ld: parents %ld, tested %ld (with repeats), pass %ld\n",n,SH,OF,parents,tested,pass);if(f)fclose(f);}
}
