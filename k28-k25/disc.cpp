// disconnected slack graphs on 22 points: product of component determinants must be a square. Fingerprint = Legendre symbols mod 62 large primes.
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long L;static vector<L> P;
L pw(L a,L e,L p){L r=1;while(e){if(e&1)r=(unsigned __int128)r*a%p;a=(unsigned __int128)a*a%p;e>>=1;}return r;}
bool isp(L n){for(L d=2;d*d<=n;d++)if(n%d==0)return false;return true;}
L det(const signed char*N,int n,L p){L a[20][20];for(int i=0;i<n;i++)for(int j=0;j<n;j++){long x=(i==j?21:0)-4*N[i*20+j];a[i][j]=x<0?x+p:x;}L d=1;for(int k=0;k<n;k++){int q=k;while(q<n&&!a[q][k])q++;if(q==n)return 0;if(q!=k){for(int j=0;j<n;j++)swap(a[q][j],a[k][j]);d=p-d;}d=d*a[k][k]%p;L iv=pw(a[k][k],p-2,p);for(int i=k+1;i<n;i++)if(a[i][k]){L m=a[i][k]*iv%p;for(int j=k;j<n;j++)a[i][j]=(a[i][j]+(p-m)*a[k][j])%p;}}return d%p;}
int main(int c,char**v){int K=atoi(v[1]);int top=atoi(v[2]),tot=atoi(v[3]);for(L x=(1<<29)+1;(int)P.size()<K;x+=2)if(isp(x))P.push_back(x);
 map<int,vector<L>> F;long zero=0;map<int,vector<vector<unsigned char>>> G;
 auto bitsof=[&](const vector<unsigned char>&k,int n,int i)->int{signed char N[400]={0};for(int q=0;q<3*n;q+=2){N[k[q]*20+k[q+1]]++;N[k[q+1]*20+k[q]]++;}L d=det(N,n,P[i]);if(!d){zero++;return 0;}return pw(d,(P[i]-1)/2,P[i])!=1;};
 for(int n=2;n<=top;n+=2){FILE*f=fopen(("C"+to_string(n)+".bin").c_str(),"rb");vector<unsigned char>k(3*n);while(fread(k.data(),1,3*n,f)==(size_t)3*n){if(2*n<=tot+2){L x=0;for(int i=0;i<K;i++)x|=(L)bitsof(k,n,i)<<i;F[n].push_back(x);}else G[n].push_back(k);}fclose(f);fprintf(stderr,"C(%d) read: %zu\n",n,F[n].size()+G[n].size());}
 // W[mx][s]: multisets with components <=mx and total s -> map fingerprint -> description
 function<void(int,int,L,string,function<void(L,string)>)> rec=[&](int mx,int s,L b,string d,function<void(L,string)> cb){if(!s){cb(b,d);return;}for(int m=min(mx,s);m>=2;m-=2){auto&V=F[m];for(size_t i=0;i<V.size();i++)rec(m,s-m,b^V[i],d+" "+to_string(m)+"#"+to_string(i),cb);}};
 set<string> hit;long np=0;
 for(int m=min(top,tot-2);m>=2;m-=2){unordered_map<L,vector<string>> R;rec(m,tot-m,0,"",[&](L b,string d){np++;auto&z=R[b];if(z.size()<50)z.push_back(d);});size_t cnt=!G[m].empty()?G[m].size():F[m].size();vector<L> keys;for(auto&z:R)keys.push_back(z.first);for(size_t i=0;i<cnt;i++){L me;if(!G[m].empty()){me=0;vector<L> left=keys;for(int q=0;q<K&&!left.empty();q++){L w=bitsof(G[m][i],m,q);me|=w<<q;size_t t=0;for(L x:left)if((x>>q&1)==w)left[t++]=x;left.resize(t);}if(left.empty())continue;}else me=F[m][i];auto it=R.find(me);if(it!=R.end())for(auto&d:it->second){vector<string> t;stringstream ss(d);string w;while(ss>>w)t.push_back(w);t.push_back(to_string(m)+"#"+to_string(i));sort(t.begin(),t.end());string o;for(auto&x:t)o+=x+" ";hit.insert(o);}}fprintf(stderr,"largest %d: rest combos %ld\n",m,np);}
 for(auto&h:hit)puts(h.c_str());fprintf(stderr,"DONE disconnected: zero symbols %ld, square combos %zu\n",zero,hit.size());}
