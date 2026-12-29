// all multisets of 22 offsets in [-8,5], even handshake, passing the point-by-point slack test
#include <cstdio>
#include <cstdlib>
int v[22],cnt=0;long seen=0;
static inline int pos(int z){return z>0?z:0;}
bool okall(){ // v nonincreasing
  int s=0;for(int i=0;i<22;i++)s+=v[i];if(s&1)return false;
  for(int i=0;i<22;i++){if(i&&v[i]==v[i-1])continue;int a=v[i],d=12+a,bud=3+a*a,l=0,k=0;
    for(int j=21;j>=0;j--){if(j==i)continue;if(k<d)l+=pos(a+v[j]-1);else l+=pos(-1-a-v[j]);k++;if(l>bud)return false;}}
  return true;}
void rec(int i,int hi){if(i==22){seen++;if(okall()){cnt++;for(int j=0;j<22;j++)printf("%d ",v[j]);puts("");}return;}
  // prune: value v[0]=a needs its 12+a smallest others small; check when only few remain is enough for speed
  for(int x=hi;x>=-8;x--){v[i]=x;
    if(i==21-0||true){int a=v[0],m=12+a; // positions >=22-m are the bottom m; elements already placed there
      int l=0;for(int j=22-m;j<=i;j++)if(j>0)l+=pos(a+v[j]-1);if(l>3+a*a)continue;}
    rec(i+1,x);}}
int main(){for(int a=5;a>=-8;a--){v[0]=a;rec(1,a);}fprintf(stderr,"enumerated %ld, passed %d\n",seen,cnt);}
