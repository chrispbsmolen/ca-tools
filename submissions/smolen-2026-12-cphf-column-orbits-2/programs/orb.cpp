// orb.cpp: affine covering perfect hash families SCPHF(n; k, q, t) with k = m*s + f columns,
// s orbits of a shift of order m and f further columns in orbits of length 1 (m=1 means no symmetry, use f=0).
// Row entry of column (j,c) is D_i^c x_ij with D_i of order m fixing the first coordinate, first coordinate 1.
// Local search: pick an uncovered t-set, try a few (row, orbit) pairs, score every point of AG(t-1,q) for that
// orbit on the t-sets no other row covers, move to the best one (tabu on the pair).
// Optional restricted pairs: rows 2i,2i+1 agree in their first d_i coordinates.
// The shift D_i is one Jordan block (m = p), a diagonal matrix (m divides q-1), or block diagonal from distinct
// irreducible factors of x^m - 1 with x - 1 first (other m).
// usage: orb t q m s n seed maxmoves tries tabu out [d1,d2,..]
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <map>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
using namespace std; typedef unsigned char u8; typedef uint64_t u64; typedef unsigned short u16;
int t,q,m,s,n,k; u8 AD[32][32],SB[32][32],ML[32][32],IV[32];
u64 S[2]; static inline u64 rotl(u64 x,int r){return x<<r|x>>(64-r);}
static inline u64 rnd(){u64 a=S[0],b=S[1],r=a+b;b^=a;S[0]=rotl(a,24)^b^(b<<16);S[1]=rotl(b,37);return r;}
static inline int ri(int x){return (int)((rnd()>>33)%x);}
void field(){int p=q,e=1;for(int f:{2,3,5})if(q%f==0&&q>f){p=f;e=0;int z=q;while(z>1)z/=f,e++;}
  // Conway polynomials, low to high, monic term left out
  map<int,vector<int>> C={{4,{1,1}},{8,{1,1,0}},{16,{1,1,0,0}},{9,{2,2}},{27,{1,2,0}},{25,{2,4}}};
  for(int a=0;a<q;a++)for(int b=0;b<q;b++){ if(e==1){AD[a][b]=(a+b)%q;SB[a][b]=(a-b+q)%q;ML[a][b]=a*b%q;}
    else{int x[8]={0},y[8]={0};int z=a;for(int i=0;i<e;i++)x[i]=z%p,z/=p;z=b;for(int i=0;i<e;i++)y[i]=z%p,z/=p;int ad=0,sb=0;for(int i=e-1;i>=0;i--){ad=ad*p+(x[i]+y[i])%p;sb=sb*p+(x[i]-y[i]+p)%p;}AD[a][b]=ad;SB[a][b]=sb;
      int w[16]={0};for(int i=0;i<e;i++)for(int j=0;j<e;j++)w[i+j]+=x[i]*y[j];auto&c=C[q];for(int i=2*e-2;i>=e;i--){int h=w[i]%p;w[i]=0;for(int j=0;j<e;j++)w[i-e+j]+=h*(p-c[j]);}int r=0;for(int i=e-1;i>=0;i--)r=r*p+w[i]%p;ML[a][b]=r;}}
  for(int a=1;a<q;a++)for(int b=1;b<q;b++)if(ML[a][b]==1)IV[a]=b;}
typedef array<u8,8> V;
vector<vector<V>> P; // P[row][col]
vector<array<array<u8,8>,8>> D; // D[row] matrix
int npt; vector<V> pts;
V app(const array<array<u8,8>,8>&A,const V&x){V y{};for(int i=0;i<t;i++){u8 z=0;for(int l=0;l<t;l++)z=AD[z][ML[A[i][l]][x[l]]];y[i]=z;}return y;}
static inline bool indep(const V*R,const u8*T){u8 a[8][8];for(int i=0;i<t;i++)memcpy(a[i],&R[T[i]],8);
  for(int c=0;c<t-1;c++){int p=c;while(p<t&&!a[p][c])p++;if(p==t)return false;if(p!=c){u64 x,y;memcpy(&x,a[p],8);memcpy(&y,a[c],8);memcpy(a[p],&y,8);memcpy(a[c],&x,8);}
    const u8*iv=ML[IV[a[c][c]]];for(int i=c+1;i<t;i++)if(a[i][c]){const u8*f=ML[iv[a[i][c]]];for(int j=c+1;j<t;j++)a[i][j]=SB[a[i][j]][f[a[c][j]]];}}
  return a[t-1][t-1];}
// normal of the span of t-1 vectors; false if dependent
static inline bool normal(const V*R,const u8*T,int skip,u8*w){u8 a[8][8];int r=0;for(int i=0;i<t;i++)if(i!=skip)memcpy(a[r++],&R[T[i]],8);
  int pv[8];bool isp[8]={0};int rr=0;for(int c=0;c<t&&rr<t-1;c++){int p=rr;while(p<t-1&&!a[p][c])p++;if(p==t-1)continue;if(p!=rr){u8 x[8];memcpy(x,a[p],8);memcpy(a[p],a[rr],8);memcpy(a[rr],x,8);}
    const u8*iv=ML[IV[a[rr][c]]];for(int j=c;j<t;j++)a[rr][j]=iv[a[rr][j]];for(int i=0;i<t-1;i++)if(i!=rr&&a[i][c]){const u8*f=ML[a[i][c]];for(int j=c;j<t;j++)a[i][j]=SB[a[i][j]][f[a[rr][j]]];}pv[rr++]=c;isp[c]=true;}
  if(rr<t-1)return false;int fr=0;while(isp[fr])fr++;memset(w,0,8);w[fr]=1;for(int i=0;i<t-1;i++)w[pv[i]]=SB[0][a[i][fr]];return true;}
int main(int c,char**v){t=atoi(v[1]);q=atoi(v[2]);m=atoi(v[3]);s=atoi(v[4]);n=atoi(v[5]);u64 seed=atoll(v[6]);long mx=atol(v[7]);int tries=atoi(v[8]),tabu=atoi(v[9]);string out=v[10];
  vector<int> pd;if(c>11){stringstream ss(v[11]);string x;while(getline(ss,x,','))pd.push_back(stoi(x));}
  double TE=getenv("TE")?atof(getenv("TE")):0,TS=TE,TF=getenv("TF")?atof(getenv("TF")):TE;int UNI=getenv("UNI")?atoi(getenv("UNI")):0;field();k=m*s;S[0]=seed*0x9E3779B97F4A7C15ULL+1;S[1]=seed^0xD1B54A32D192ED03ULL;for(int i=0;i<20;i++)rnd();
  npt=1;for(int i=1;i<t;i++)npt*=q;pts.resize(npt);for(int a=0;a<npt;a++){V x{};x[0]=1;int z=a;for(int i=t-1;i>=1;i--){x[i]=z%q;z/=q;}pts[a]=x;}
  D.resize(n); for(int i=0;i<n;i++){auto&A=D[i];for(auto&r:A)r.fill(0);for(int a=0;a<t;a++)A[a][a]=1;
    if(m>1&&(q-1)%m==0){int g=1;for(int a=2;a<q;a++){int o=1,x=a;while(x!=1)x=ML[x][a],o++;if(o==q-1){g=a;break;}}int h=1;for(int a=0;a<(q-1)/m;a++)h=ML[h][g];
      int x=1;for(int a=0;a<t;a++){A[a][a]=x;x=ML[x][h];}}
    else if(m==q||(m>1&&q%m==0)){int pp=q;for(int f:{2,3,5})if(q%f==0)pp=f;int bl=m; /* Jordan blocks of size at most m (m a power of p) */ for(int a=1;a<t;a++)if(a%bl)A[a][a-1]=1;(void)pp;}
    else if(m>1){ // block diagonal: distinct irreducible factors of x^m-1 of degree 1 to 3, the factor x-1 first, degrees adding to t
      static vector<vector<int>> F; // x^d = sum F[e] x^e
      if(F.empty())for(int d=1;d<=3;d++){int tot=1;for(int e=0;e<d;e++)tot*=q;for(int z=0;z<tot;z++){vector<int> f(d);int y=z;for(int e=0;e<d;e++){f[e]=y%q;y/=q;}if(!f[0])continue;
          if(d==1&&f[0]==1)continue;bool irr=true;if(d>1)for(int r=0;r<q&&irr;r++){int v=0;for(int e=d-1;e>=0;e--)v=AD[ML[v][r]][f[e]];int p=1;for(int e=0;e<d;e++)p=ML[p][r];if(v==p)irr=false;}if(!irr)continue;
          array<int,3> x{};x[0]=1;array<int,3> x0=x;for(int b=0;b<m;b++){int h=x[d-1];for(int e=d-1;e>=0;e--)x[e]=AD[e?x[e-1]:0][ML[h][f[e]]];}if(x==x0)F.push_back(f);}}
      bool ok=false;for(int tr=0;tr<10000&&!ok;tr++){vector<int> o(F.size());iota(o.begin(),o.end(),0);for(int a=(int)o.size()-1;a>0;a--)swap(o[a],o[ri(a+1)]);int sum=1;vector<int> pick;for(int a:o)if(sum+(int)F[a].size()<=t){pick.push_back(a);sum+=F[a].size();}
        if(sum!=t)continue;ok=true;for(auto&r:A)r.fill(0);A[0][0]=1;int b=1;for(int a:pick){int d=F[a].size();for(int e=0;e<d;e++){if(e)A[b+e][b+e-1]=1;A[b+e][b+d-1]=AD[A[b+e][b+d-1]][F[a][e]];}b+=d;}}
      if(!ok){puts("bad m");return 2;}}}
  vector<u8> T;{int x[8];for(int i=0;i<t;i++)x[i]=i;for(;;){bool ok=true,h=false;for(int i=0;i<t;i++)if(x[i]%m==0)h=true;ok=h;
      for(int a=0;a<t&&ok;a++){int sh=x[a]%m;if(!sh)continue;u8 y[8];for(int i=0;i<t;i++)y[i]=x[i]/m*m+((x[i]%m-sh+m)%m);sort(y,y+t);for(int i=0;i<t;i++){if(y[i]<x[i]){ok=false;break;}if(y[i]>x[i])break;}}
      if(ok)for(int i=0;i<t;i++)T.push_back(x[i]);int i=t-1;while(i>=0&&x[i]==k-t+i)i--;if(i<0)break;x[i]++;for(int j=i+1;j<t;j++)x[j]=x[j-1]+1;}}
  int nT=T.size()/t;vector<vector<int>> LJ(s);for(int a=0;a<nT;a++){int last=-1;for(int i=0;i<t;i++){int j=T[a*t+i]/m;if(j!=last)LJ[j].push_back(a);last=j;}}
  P.assign(n,vector<V>(k));auto setx=[&](int i,int j,V x){for(int b=0;b<m;b++){P[i][j*m+b]=x;x=app(D[i],x);}};
  auto dof=[&](int i){return i/2<(int)pd.size()?pd[i/2]:0;};
  for(int i=0;i<n;i++)for(int j=0;j<s;j++){V x=pts[ri(npt)];if(i%2&&dof(i))for(int a=0;a<dof(i);a++)x[a]=P[i-1][j*m][a];setx(i,j,x);}
  // INIT=file INITM=m0: start from a family built with orbit length m0 (a multiple of m), orbits split into cosets
  if(getenv("INIT")){ifstream in(getenv("INIT"));int m0=atoi(getenv("INITM")),rr=m0/m;for(int i=0;i<n;i++){vector<V> w(k);for(int b=0;b<k;b++){long z;in>>z;V x{};for(int e=t-1;e>=0;e--){x[e]=z%q;z/=q;}w[b]=x;}
      for(int j=0;j<k/m0;j++)for(int a=0;a<rr;a++){int J=j*rr+a;setx(i,J,w[j*m0+a]);for(int b=0;b<m;b++)if(P[i][J*m+b]!=w[j*m0+a+b*rr]){puts("init does not match the shift");return 4;}}}}
  vector<vector<V>> BP; vector<u16> un(nT,0);u16 full=(1<<n)-1; // bit set: row fails
  for(int i=0;i<n;i++)for(int a=0;a<nT;a++)if(!indep(P[i].data(),&T[a*t]))un[a]|=1<<i;
  vector<int> U,pos(nT,-1);auto addU=[&](int a){if(pos[a]<0){pos[a]=U.size();U.push_back(a);}};auto delU=[&](int a){if(pos[a]>=0){int b=U.back();U[pos[a]]=b;pos[b]=pos[a];U.pop_back();pos[a]=-1;}};
  for(int a=0;a<nT;a++)if(un[a]==full)addU(a);
  vector<vector<long>> tb(n,vector<long>(s,0));vector<int> sc(npt);size_t best=U.size();long lastimp=0;
  vector<int> w_i; double t0=clock();
  for(long mv=1;mv<=mx;mv++){ if(U.empty())break; if(TS>0)TE=TS*pow(TF/TS,(double)mv/mx);
    int a=U[ri(U.size())];int bd=1<<30,bi=-1,bj=-1,bx=-1;
    for(int tr=0;tr<tries;tr++){int i=ri(n),j=(UNI&&ri(100)<UNI)?ri(s):T[a*t+ri(t)]/m;if(tb[i][j]>mv)continue;
      u16 need=full&~(1<<i);sc.assign(npt,0);int cst=0;vector<int> multi;int old=0;
      for(int b:LJ[j])if((un[b]&need)==need){if(un[b]==full)old++;const u8*X=&T[b*t];int mu=0,sk=-1;for(int z=0;z<t;z++)if(X[z]/m==j)mu++,sk=z;
        if(mu>1){multi.push_back(b);continue;}
        u8 w[8];if(!normal(P[i].data(),X,sk,w)){cst++;continue;}
        // column X[sk] = D^c x : w.(D^c x) = (w D^c).x
        for(int e=X[sk]%m;e>0;e--){u8 y[8]={0};for(int l=0;l<t;l++){u8 z=0;for(int g=0;g<t;g++)z=AD[z][ML[w[g]][D[i][g][l]]];y[l]=z;}memcpy(w,y,8);}
        int la=t-1;while(la>0&&!w[la])la--;if(la==0)continue; // never zero on x0=1
        // solve x[la]
        const u8*iv=ML[IV[w[la]]];int st=1;for(int z=t-1;z>la;z--)st*=q;int hi=npt/(st*q);
        for(int h=0;h<hi;h++){u8 z=w[0];int g=h;for(int y=la-1;y>=1;y--){z=AD[z][ML[w[y]][g%q]];g/=q;}int xl=iv[SB[0][z]];int*p=&sc[(h*q+xl)*st];for(int y=0;y<st;y++)p[y]++;}}
      int lo=0,cntx=npt; int dd=dof(i); if(dd){lo=0;int z=0;const V&cur=P[i][j*m];for(int y=1;y<dd;y++)z=z*q+cur[y];cntx=1;for(int y=dd;y<t;y++)cntx*=q;lo=z*cntx;}
      int curx=0;for(int y=1;y<t;y++)curx=curx*q+P[i][j*m][y];
      // candidates by partial score, then exact on sets with several columns in the orbit
      int loc=1<<30,lx=-1;
      if(TE>0&&multi.empty()){ // heat bath over every point at temperature TE
        int hs=0;for(int x=lo;x<lo+cntx;x++)hs=max(hs,sc[x]);static vector<long> H;H.assign(hs+1,0);for(int x=lo;x<lo+cntx;x++)H[sc[x]]++;
        int mn=0;while(!H[mn])mn++;double Z=0;for(int l=mn;l<=hs;l++)Z+=H[l]*exp(-(l-mn)/TE);double u=(rnd()>>11)*0x1p-53*Z;int l=mn;for(;l<hs;l++){u-=H[l]*exp(-(l-mn)/TE);if(u<0)break;}
        while(!H[l])l--;long r=ri(H[l]);for(int x=lo;x<lo+cntx;x++)if(sc[x]==l&&r--==0){lx=x;break;}loc=l;}
      else if(TE>0){ // Metropolised independent draws: propose from the single-column score, accept with the sets that hold several columns
        static vector<double> C;C.resize(cntx);int mn=1<<30;for(int x=lo;x<lo+cntx;x++)mn=min(mn,sc[x]);double Z=0;static double ex[4096];for(int l=0;l<4096;l++)ex[l]=exp(-l/TE);for(int x=0;x<cntx;x++){Z+=ex[min(4095,sc[lo+x]-mn)];C[x]=Z;}
        vector<V> sv(P[i].begin()+j*m,P[i].begin()+j*m+m);auto mc=[&](){int z=0;for(int b:multi)z+=!indep(P[i].data(),&T[b*t]);return z;};int cz=mc();lx=curx;
        for(int h=0;h<8;h++){double u=(rnd()>>11)*0x1p-53*Z;int x=lo+(lower_bound(C.begin(),C.end(),u)-C.begin());if(x>=lo+cntx)x=lo+cntx-1;setx(i,j,pts[x]);int z=mc();if(z<=cz||(rnd()>>11)*0x1p-53<exp((cz-z)/TE)){cz=z;lx=x;}}
        loc=sc[lx]+cz;copy(sv.begin(),sv.end(),P[i].begin()+j*m);}
      else if(multi.empty()){int nb=0;for(int x=lo;x<lo+cntx;x++)if(x!=curx){if(sc[x]<loc){loc=sc[x];lx=x;nb=1;}else if(sc[x]==loc&&ri(++nb)==0)lx=x;}}
      else{ // visit points in order of partial score
        int mxs=0;static vector<vector<int>> bk;for(auto&y:bk)y.clear();for(int x=lo;x<lo+cntx;x++)if(x!=curx){if(sc[x]>=(int)bk.size())bk.resize(sc[x]+1);bk[sc[x]].push_back(x);mxs=max(mxs,sc[x]);}
        vector<V> sv(P[i].begin()+j*m,P[i].begin()+j*m+m);int seen=0;
        for(int l=0;l<=mxs&&l<loc&&seen<60;l++){auto&B=bk[l];while(!B.empty()&&seen<60&&l<loc){int r=ri(B.size());int x=B[r];B[r]=B.back();B.pop_back();seen++;setx(i,j,pts[x]);int z=l;for(int b:multi){if(!indep(P[i].data(),&T[b*t]))if(++z>=loc)break;}if(z<loc){loc=z;lx=x;}}}
        copy(sv.begin(),sv.end(),P[i].begin()+j*m);}
      if(lx<0)continue; int dl=loc+cst-old;if(dl<bd){bd=dl;bi=i;bj=j;bx=lx;}}
    if(bi<0)continue; {int cx=0;for(int y=1;y<t;y++)cx=cx*q+P[bi][bj*m][y];if(cx==bx)continue;}
    setx(bi,bj,pts[bx]);tb[bi][bj]=mv+tabu+ri(tabu+1);u16 bt=1<<bi;
    for(int b:LJ[bj]){bool f=!indep(P[bi].data(),&T[b*t]);if(f)un[b]|=bt;else un[b]&=~bt;if(un[b]==full)addU(b);else delU(b);}
    if(U.size()<best){best=U.size();lastimp=mv;BP=P;if(getenv("VERB"))printf(" mv=%ld best=%zu %.1fs\n",mv,best,(clock()-t0)/CLOCKS_PER_SEC),fflush(stdout);}
  }
  if(U.empty()){FILE*f=fopen(out.c_str(),"w");for(int a=0;a<n;a++)for(int b=0;b<k;b++){long z=0;for(int e=0;e<t;e++)z=z*q+P[a][b][e];fprintf(f,"%ld%c",z,b==k-1?'\n':' ');}fclose(f);}
  else if(BP.size()){FILE*f=fopen((out+".best").c_str(),"w");for(int a=0;a<n;a++)for(int b=0;b<k;b++){long z=0;for(int e=0;e<t;e++)z=z*q+BP[a][b][e];fprintf(f,"%ld%c",z,b==k-1?'\n':' ');}fclose(f);}
  printf("%s t=%d q=%d k=%d m=%d s=%d n=%d seed=%llu best=%zu sets=%d lastimp=%ld time=%.0fs\n",U.empty()?"FOUND":"fail",t,q,k,m,s,n,(unsigned long long)seed,best,nT,lastimp,(clock()-t0)/CLOCKS_PER_SEC);return U.empty()?0:1;}
