#include "w.h"
// emit up to K random wheels per hub/colour; out rows: colour, hub, cyc[7] (-1 pad)
static mt19937 R(1);static int P[8];
static bool go(const U*a,U av,int cur,int d,int L,int s,long&bud){if(--bud<0)return false;if(d==L)return a[cur]>>s&1;U m=a[cur]&av;int xs[32],k=0;while(m){xs[k++]=__builtin_ctz(m);m&=m-1;}
 for(int i=k-1;i>0;i--)swap(xs[i],xs[R()%(i+1)]);for(int i=0;i<k;i++){P[d]=xs[i];if(go(a,av&~(1u<<xs[i]),xs[i],d+1,L,s,bud))return true;}return false;}
extern "C" int wheels(int n,const int*M,int K,int*out){G g;g.n=n;memset(g.a,0,sizeof g.a);for(int i=0;i<n;i++)for(int j=0;j<i;j++)g.set(i,j,M[i*n+j]);
 int c=0;for(int k=0;k<2;k++){int L=6+k;for(int h=0;h<n;h++){U S=g.a[k][h];for(int t=0;t<K;t++){bool any=false;int off=R()%n;for(int q=0;q<n&&!any;q++){int s=(q+off)%n;if(!(S>>s&1))continue;P[0]=s;long b=1L<<40;if(go(g.a[k],S&~(1u<<s),s,1,L,s,b)){any=true;int*o=out+9*c++;o[0]=k;o[1]=h;for(int i=0;i<7;i++)o[2+i]=i<L?P[i]:-1;}}if(!any)break;}}}return c;}
