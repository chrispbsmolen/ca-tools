// st.cpp: cover starter search, t = 2 or 3. Array = all cyclic shifts of b base rows of length k, each with the g powers of a
// symbol permutation (cycles of length g on symbols 0.., the last f symbols fixed), plus constant rows on c symbols.
// Constant rows sit on the fixed symbols first, then on whole cycles. N = b*g*k + c.
// usage: st t v k b g f c seed moves T0 T1 out
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std; typedef uint64_t u64; u64 S[2]; static inline u64 rl(u64 x,int r){return x<<r|x>>(64-r);}
static inline u64 rnd(){u64 a=S[0],b=S[1],r=a+b;b^=a;S[0]=rl(a,24)^b^(b<<16);S[1]=rl(b,37);return r;}
static inline int ri(int n){return ((rnd()>>32)*n)>>32;}
int main(int ac,char**v_){int t=atoi(v_[1]),v=atoi(v_[2]),k=atoi(v_[3]),b=atoi(v_[4]),g=atoi(v_[5]),f=atoi(v_[6]),c=atoi(v_[7]);u64 sd=atoll(v_[8]);double mv=atof(v_[9]),T0=atof(v_[10]),T1=atof(v_[11]);
  if((v-f)%g){puts("bad g");return 2;}S[0]=sd*0x9E3779B97F4A7C15ULL+1;S[1]=sd^0xD1B54A32D192ED03ULL;for(int i=0;i<20;i++)rnd();
  int P[16][32];for(int e=0;e<g;e++)for(int a=0;a<v;a++)P[e][a]=a>=v-f?a:a/g*g+(a%g+e)%g;
  // orbits of t-sets {0,d} or {0,d,e}, and for each a list of (orbit, offsets) touching a cell
  int vt=t==2?v*v:v*v*v;vector<int> O; // offsets
  if(t==2){for(int d=1;d<=k/2;d++){O.push_back(d);O.push_back(0);}}
  else for(int d=1;d<k;d++)for(int e=d+1;e<k;e++){int a[3]={0,d,e};bool ok=true;for(int s:{d,e}){int x=(k-s)%k,y=((d+k-s)%k)?(d+k-s)%k:(e+k-s)%k;int z[3]={0,0,0};int q1=(0+k-s)%k,q2=(d+k-s)%k,q3=(e+k-s)%k;int lo=0,m1,m2;int w[3]={q1,q2,q3};for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)if(w[j]<w[i])swap(w[i],w[j]);m1=w[1];m2=w[2];(void)x;(void)y;(void)z;(void)lo;(void)a;if(m1<d||(m1==d&&m2<e)){ok=false;break;}}if(ok){O.push_back(d);O.push_back(e);}}
  int nO=O.size()/2;vector<int> C((size_t)nO*vt,0);vector<int> X(b*k);for(auto&x:X)x=ri(v);
  auto idx=[&](int o,int i,const int*x,int e)->int{int a=P[e][x[i]],p=P[e][x[(i+O[2*o])%k]];return t==2?a*v+p:(a*v+p)*v+P[e][x[(i+O[2*o+1])%k]];};
  long cost=0;for(int o=0;o<nO;o++){for(int a=0,m=0;m<c;m++){a=m<f?v-f+m:m-f;C[(size_t)o*vt+(t==2?a*v+a:(a*v+a)*v+a)]++;}for(int r=0;r<b;r++)for(int i=0;i<k;i++)for(int e=0;e<g;e++)C[(size_t)o*vt+idx(o,i,&X[r*k],e)]++;}
  for(int x:C)cost+=!x;
  auto upd=[&](int r,int p,int d){long z=0;int*x=&X[r*k];for(int o=0;o<nO;o++){int*q=&C[(size_t)o*vt];int s[3]={p,(p-O[2*o]+k)%k,(p-O[2*o+1]+k)%k};int w=t;for(int j=0;j<w;j++){bool dup=false;for(int l=0;l<j;l++)if(s[l]==s[j])dup=true;if(dup)continue;for(int e=0;e<g;e++){int&n=q[idx(o,s[j],x,e)];if(d<0){if(--n==0)z++;}else{if(n++==0)z--;}}}}return z;};
  long best=cost;double T=T0;u64 M=(u64)mv;for(u64 m=0;m<M&&cost;m++){if(!(m&1023))T=T0*pow(T1/T0,(double)m/M);int r=ri(b),p=ri(k),o=X[r*k+p],n=ri(v-1);if(n>=o)n++;long d=upd(r,p,-1);X[r*k+p]=n;d+=upd(r,p,1);if(d<=0||(rnd()>>11)*0x1p-53<exp(-d/T)){cost+=d;if(cost<best)best=cost;}else{upd(r,p,-1);X[r*k+p]=o;upd(r,p,1);}}
  int N=b*g*k+c;if(!cost){FILE*h=fopen(v_[12],"w");for(int r=0;r<b;r++)for(int e=0;e<g;e++)for(int s=0;s<k;s++)for(int i=0;i<k;i++)fprintf(h,"%d%c",P[e][X[r*k+(i+s)%k]],i==k-1?'\n':' ');for(int m=0;m<c;m++){int a=m<f?v-f+m:m-f;for(int i=0;i<k;i++)fprintf(h,"%d%c",a,i==k-1?'\n':' ');}fclose(h);}
  printf("%s t=%d v=%d k=%d N=%d b=%d g=%d f=%d c=%d seed=%llu best=%ld\n",cost?"fail":"FOUND",t,v,k,N,b,g,f,c,(unsigned long long)sd,best);return cost?1:0;}
