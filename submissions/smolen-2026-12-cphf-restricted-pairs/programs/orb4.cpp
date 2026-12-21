// orb4.cpp: affine covering perfect hash families SCPHF(n; k, q, t) with column orbits and restricted pairs of rows.
// Columns: s orbits of a shift of order m (m = 1: no symmetry). Row i, column (j, c) holds D_i^c x_ij, first coordinate 1.
// The shift D_i is one Jordan block (m = p), a diagonal matrix (m divides q-1), or block diagonal from distinct
// irreducible factors of x^m - 1 with x - 1 first (other m).
// Pairs: rows 2p and 2p+1 agree in their first d_p coordinates in every column (d_p from the list, "-" for none).
// Drop: columns left out of the family at the end (a comma list of column numbers, "-" for none). A t-set is
// required when one of its shifts avoids every dropped column.
// Search: take an uncovered t-set, try a few moves and make the best one (tabu on the move). A tail move gives one
// row a new vector on one column orbit, keeping the coordinates it shares with its partner. A head move gives both
// rows of a pair new shared coordinates on one column orbit. Every candidate is scored exactly on the t-sets that no
// other row covers.
// usage: orb4 t q m s n seed maxmoves tries tabu out [pairs|-] [drop|-]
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
typedef array<u8,8> V; typedef array<array<u8,8>,8> Mat;
vector<vector<V>> P; vector<Mat> D;
V app(const Mat&A,const V&x){V y{};for(int i=0;i<t;i++){u8 z=0;for(int l=0;l<t;l++)z=AD[z][ML[A[i][l]][x[l]]];y[i]=z;}return y;}
static inline bool indep(const V*R,const u8*T){u8 a[8][8];for(int i=0;i<t;i++)memcpy(a[i],&R[T[i]],8);
  for(int c=0;c<t-1;c++){int p=c;while(p<t&&!a[p][c])p++;if(p==t)return false;if(p!=c){u64 x,y;memcpy(&x,a[p],8);memcpy(&y,a[c],8);memcpy(a[p],&y,8);memcpy(a[c],&x,8);}
    const u8*iv=ML[IV[a[c][c]]];for(int i=c+1;i<t;i++)if(a[i][c]){const u8*f=ML[iv[a[i][c]]];for(int j=c+1;j<t;j++)a[i][j]=SB[a[i][j]][f[a[c][j]]];}}
  return a[t-1][t-1];}
// normal of the span of the t-1 vectors other than skip; false if they are dependent
static inline bool normal(const V*R,const u8*T,int skip,u8*w){u8 a[8][8];int r=0;for(int i=0;i<t;i++)if(i!=skip)memcpy(a[r++],&R[T[i]],8);
  int pv[8];bool isp[8]={0};int rr=0;for(int c=0;c<t&&rr<t-1;c++){int p=rr;while(p<t-1&&!a[p][c])p++;if(p==t-1)continue;if(p!=rr){u8 x[8];memcpy(x,a[p],8);memcpy(a[p],a[rr],8);memcpy(a[rr],x,8);}
    const u8*iv=ML[IV[a[rr][c]]];for(int j=c;j<t;j++)a[rr][j]=iv[a[rr][j]];for(int i=0;i<t-1;i++)if(i!=rr&&a[i][c]){const u8*f=ML[a[i][c]];for(int j=c;j<t;j++)a[i][j]=SB[a[i][j]][f[a[rr][j]]];}pv[rr++]=c;isp[c]=true;}
  if(rr<t-1)return false;int fr=0;while(isp[fr])fr++;memset(w,0,8);w[fr]=1;for(int i=0;i<t-1;i++)w[pv[i]]=SB[0][a[i][fr]];return true;}
// w <- w D^e
static inline void shiftw(u8*w,const Mat&A,int e){for(;e>0;e--){u8 y[8]={0};for(int l=0;l<t;l++){u8 z=0;for(int g=0;g<t;g++)z=AD[z][ML[w[g]][A[g][l]]];y[l]=z;}memcpy(w,y,8);}}
// add 1 to sc[idx] on the solutions of r (at most 2) equations E x = c in nv unknowns, idx = sum x[l] q^(nv-1-l).
// returns 0 for no solution, 2 if every point is a solution (nothing is added), 1 otherwise
static int addAff(int r,u8 E[2][8],u8*c,int nv,int*sc){int piv[2],rk=0;
  for(int col=0;col<nv&&rk<r;col++){int p=rk;while(p<r&&!E[p][col])p++;if(p==r)continue;
    if(p!=rk){for(int l=0;l<nv;l++)swap(E[p][l],E[rk][l]);swap(c[p],c[rk]);}
    u8 iv=IV[E[rk][col]];for(int l=0;l<nv;l++)E[rk][l]=ML[iv][E[rk][l]];c[rk]=ML[iv][c[rk]];
    for(int i=0;i<r;i++)if(i!=rk&&E[i][col]){u8 f=E[i][col];for(int l=0;l<nv;l++)E[i][l]=SB[E[i][l]][ML[f][E[rk][l]]];c[i]=SB[c[i]][ML[f][c[rk]]];}
    piv[rk++]=col;}
  for(int i=rk;i<r;i++)if(c[i])return 0;
  if(rk==0)return 2;
  int fr[8],nf=0;for(int l=0;l<nv;l++){bool ip=false;for(int i=0;i<rk;i++)if(piv[i]==l)ip=true;if(!ip)fr[nf++]=l;}
  int pw[8];pw[nv-1]=1;for(int l=nv-2;l>=0;l--)pw[l]=pw[l+1]*q;int tot=1;for(int i=0;i<nf;i++)tot*=q;u8 x[8];
  for(int z=0;z<tot;z++){int y=z,idx=0;for(int i=0;i<nf;i++){x[i]=y%q;y/=q;idx+=x[i]*pw[fr[i]];}
    for(int i=0;i<rk;i++){u8 v=c[i];for(int f=0;f<nf;f++)v=SB[v][ML[E[i][fr[f]]][x[f]]];idx+=v*pw[piv[i]];}
    sc[idx]++;}
  return 1;}
int main(int c,char**v){if(c<11){puts("usage: orb4 t q m s n seed maxmoves tries tabu out [pairs|-] [drop|-]");return 2;}
  t=atoi(v[1]);q=atoi(v[2]);m=atoi(v[3]);s=atoi(v[4]);n=atoi(v[5]);u64 seed=atoll(v[6]);long mx=atol(v[7]);int tries=atoi(v[8]),tabu=atoi(v[9]);string out=v[10];
  vector<int> pd,drop;if(c>11&&strcmp(v[11],"-")){stringstream ss(v[11]);string x;while(getline(ss,x,','))pd.push_back(stoi(x));}
  if(c>12&&strcmp(v[12],"-")){stringstream ss(v[12]);string x;while(getline(ss,x,','))drop.push_back(stoi(x));}
  field();k=m*s;S[0]=seed*0x9E3779B97F4A7C15ULL+1;S[1]=seed^0xD1B54A32D192ED03ULL;for(int i=0;i<20;i++)rnd();
  int np=pd.size();if(2*np>n){puts("more pairs than rows");return 2;}for(int d:pd)if(d<2||d>t-1){puts("pair depth must be 2 to t-1");return 2;}
  vector<char> dropped(k,0);for(int x:drop){if(x<0||x>=k){puts("bad drop");return 2;}dropped[x]=1;}
  auto dof=[&](int i){return i/2<np?pd[i/2]:1;}; // shared leading coordinates (coordinate 0 is always 1)
  D.resize(n);for(int i=0;i<n;i++){auto&A=D[i];if(i%2&&i/2<np){A=D[i-1];continue;}
    for(int tr=0;;tr++){if(tr>2000){puts("no shift for this pair depth");return 2;}
      for(auto&r:A)r.fill(0);for(int a=0;a<t;a++)A[a][a]=1;
      if(m>1&&(q-1)%m==0){int g=1;for(int a=2;a<q;a++){int o=1,x=a;while(x!=1)x=ML[x][a],o++;if(o==q-1){g=a;break;}}int h=1;for(int a=0;a<(q-1)/m;a++)h=ML[h][g];
        int x=1;for(int a=0;a<t;a++){A[a][a]=x;x=ML[x][h];}}
      else if(m==q||(m>1&&q%m==0)){for(int a=1;a<t;a++)if(a%m)A[a][a-1]=1;}
      else if(m>1){static vector<vector<int>> F; // x^d = sum F[e] x^e
        if(F.empty())for(int d=1;d<=3;d++){int tot=1;for(int e=0;e<d;e++)tot*=q;for(int z=0;z<tot;z++){vector<int> f(d);int y=z;for(int e=0;e<d;e++){f[e]=y%q;y/=q;}if(!f[0])continue;
            if(d==1&&f[0]==1)continue;bool irr=true;if(d>1)for(int r=0;r<q&&irr;r++){int vv=0;for(int e=d-1;e>=0;e--)vv=AD[ML[vv][r]][f[e]];int p=1;for(int e=0;e<d;e++)p=ML[p][r];if(vv==p)irr=false;}if(!irr)continue;
            array<int,3> x{};x[0]=1;array<int,3> x0=x;for(int b=0;b<m;b++){int h=x[d-1];for(int e=d-1;e>=0;e--)x[e]=AD[e?x[e-1]:0][ML[h][f[e]]];}if(x==x0)F.push_back(f);}}
        bool ok=false;for(int t2=0;t2<10000&&!ok;t2++){vector<int> o(F.size());iota(o.begin(),o.end(),0);for(int a=(int)o.size()-1;a>0;a--)swap(o[a],o[ri(a+1)]);int sum=1;vector<int> pick;for(int a:o)if(sum+(int)F[a].size()<=t){pick.push_back(a);sum+=F[a].size();}
          if(sum!=t)continue;ok=true;for(auto&r:A)r.fill(0);A[0][0]=1;int b=1;for(int a:pick){int d=F[a].size();for(int e=0;e<d;e++){if(e)A[b+e][b+e-1]=1;A[b+e][b+d-1]=AD[A[b+e][b+d-1]][F[a][e]];}b+=d;}}
        if(!ok){puts("bad m");return 2;}}
      bool inv=true;int d=dof(i);for(int a=0;a<d;a++)for(int b=d;b<t;b++)if(A[a][b])inv=false; // shared coordinates must stay shared along the orbit
      if(inv)break;}}
  // one t-set from each orbit of the shift, kept when a shift of it avoids the dropped columns
  vector<u8> T;{int x[8];for(int i=0;i<t;i++)x[i]=i;for(;;){bool ok=false;for(int i=0;i<t;i++)if(x[i]%m==0)ok=true;
      for(int a=0;a<t&&ok;a++){int sh=x[a]%m;if(!sh)continue;u8 y[8];for(int i=0;i<t;i++)y[i]=x[i]/m*m+((x[i]%m-sh+m)%m);sort(y,y+t);for(int i=0;i<t;i++){if(y[i]<x[i]){ok=false;break;}if(y[i]>x[i])break;}}
      if(ok&&!drop.empty()){ok=false;for(int sh=0;sh<m&&!ok;sh++){bool hit=false;for(int i=0;i<t;i++)if(dropped[x[i]/m*m+((x[i]%m+sh)%m)])hit=true;if(!hit)ok=true;}}
      if(ok)for(int i=0;i<t;i++)T.push_back(x[i]);int i=t-1;while(i>=0&&x[i]==k-t+i)i--;if(i<0)break;x[i]++;for(int j=i+1;j<t;j++)x[j]=x[j-1]+1;}}
  int nT=T.size()/t;vector<vector<int>> LJ(s);for(int a=0;a<nT;a++){int last=-1;for(int i=0;i<t;i++){int j=T[a*t+i]/m;if(j!=last)LJ[j].push_back(a);last=j;}}
  P.assign(n,vector<V>(k));auto setx=[&](int i,int j,V x){for(int b=0;b<m;b++){P[i][j*m+b]=x;x=app(D[i],x);}};
  for(int i=0;i<n;i++)for(int j=0;j<s;j++){V x{};x[0]=1;for(int a=1;a<t;a++)x[a]=ri(q);if(i%2&&i/2<np)for(int a=0;a<dof(i);a++)x[a]=P[i-1][j*m][a];setx(i,j,x);}
  vector<vector<V>> BP;vector<u16> un(nT,0);u16 full=(1<<n)-1; // bit set: row fails
  for(int i=0;i<n;i++)for(int a=0;a<nT;a++)if(!indep(P[i].data(),&T[a*t]))un[a]|=1<<i;
  vector<int> U,pos(nT,-1);auto addU=[&](int a){if(pos[a]<0){pos[a]=U.size();U.push_back(a);}};auto delU=[&](int a){if(pos[a]>=0){int b=U.back();U[pos[a]]=b;pos[b]=pos[a];U.pop_back();pos[a]=-1;}};
  for(int a=0;a<nT;a++)if(un[a]==full)addU(a);
  vector<vector<long>> tb(n,vector<long>(s,0)),tbh(np+1,vector<long>(s,0));vector<int> sc;size_t best=U.size();long lastimp=0;double t0=clock();
  int pwq[9];pwq[0]=1;for(int i=1;i<9;i++)pwq[i]=pwq[i-1]*q;
  // a move: kind 0 = tail of row i, kind 1 = head of the pair of row i; idx counts the changed coordinates, first one most significant
  auto vec=[&](int kind,int i,int j,int idx)->V{V x=P[i][j*m];int d=dof(i);int lo=kind?1:d,hi=kind?d:t;for(int l=hi-1;l>=lo;l--){x[l]=idx%q;idx/=q;}return x;};
  double TL=getenv("TL")?atof(getenv("TL")):0;long done=0; // TL: optional time limit in seconds, for exploring only
  for(long mv=1;mv<=mx;mv++){if(U.empty())break;done=mv;if(TL>0&&!(mv&15)&&(clock()-t0)/CLOCKS_PER_SEC>TL)break;
    int a=U[ri(U.size())];int bd=1<<30,bi=-1,bj=-1,bx=-1,bk=0;
    for(int tr=0;tr<tries;tr++){int i=ri(n),j=T[a*t+ri(t)]/m;int d=dof(i);bool paired=i/2<np;int kind=(paired&&ri(2))?1:0;
      int i0=i,i1=-1;if(kind){i0=i/2*2;i1=i0+1;if(tbh[i/2][j]>mv)continue;}else if(tb[i][j]>mv)continue;
      int lo=kind?1:d,hi=kind?d:t,nv=hi-lo,nc=pwq[nv];if(nv<1)continue;
      u16 need=full&~(1<<i0);if(kind)need&=~(1<<i1);sc.assign(nc,0);int cst=0,old=0;vector<int> multi;
      for(int b:LJ[j])if((un[b]&need)==need){if(un[b]==full)old++;const u8*X=&T[b*t];int mu=0,sk=-1;for(int z=0;z<t;z++)if(X[z]/m==j)mu++,sk=z;
        if(mu>1){multi.push_back(b);continue;}
        int e=X[sk]%m;
        if(!kind&&d==1){u8 w[8];if(!normal(P[i].data(),X,sk,w)){cst++;continue;}shiftw(w,D[i],e);
          int la=t-1;while(la>0&&!w[la])la--;if(la==0)continue; // w.x = w[0], never zero
          const u8*iv=ML[IV[w[la]]];int st=1;for(int z=t-1;z>la;z--)st*=q;int hn=nc/(st*q);
          for(int h=0;h<hn;h++){u8 z=w[0];int g=h;for(int y=la-1;y>=1;y--){z=AD[z][ML[w[y]][g%q]];g/=q;}int xl=iv[SB[0][z]];int*p=&sc[(h*q+xl)*st];for(int y=0;y<st;y++)p[y]++;}
          continue;}
        u8 E[2][8],cc[2];int r=0;
        for(int rw:{i0,i1}){if(rw<0)continue;u8 w[8];memset(E[r],0,8);cc[r]=0;
          if(normal(P[rw].data(),X,sk,w)){shiftw(w,D[rw],e);const V&x=P[rw][j*m];u8 z=w[0];for(int l=1;l<t;l++)if(l<lo||l>=hi)z=AD[z][ML[w[l]][x[l]]];
            for(int l=lo;l<hi;l++)E[r][l-lo]=w[l];cc[r]=SB[0][z];}
          r++;}
        int res=addAff(r,E,cc,nv,sc.data());if(res==2)cst++;}
      int curx=0;{const V&x=P[i0][j*m];for(int l=lo;l<hi;l++)curx=curx*q+x[l];}
      auto put=[&](int idx){setx(i0,j,vec(kind,i0,j,idx));if(kind)setx(i1,j,vec(kind,i1,j,idx));};
      int loc=1<<30,lx=-1;
      if(multi.empty()){int nb=0;for(int x=0;x<nc;x++)if(x!=curx){if(sc[x]<loc){loc=sc[x];lx=x;nb=1;}else if(sc[x]==loc&&ri(++nb)==0)lx=x;}}
      else{ // visit candidates in order of the score on sets with one column in the orbit, exact on the others
        int mxs=0;static vector<vector<int>> bk;for(auto&y:bk)y.clear();for(int x=0;x<nc;x++)if(x!=curx){if(sc[x]>=(int)bk.size())bk.resize(sc[x]+1);bk[sc[x]].push_back(x);mxs=max(mxs,sc[x]);}
        vector<V> sv0(P[i0].begin()+j*m,P[i0].begin()+j*m+m),sv1;if(kind)sv1.assign(P[i1].begin()+j*m,P[i1].begin()+j*m+m);int seen=0;
        for(int l=0;l<=mxs&&l<loc&&seen<60;l++){auto&B=bk[l];while(!B.empty()&&seen<60&&l<loc){int r=ri(B.size());int x=B[r];B[r]=B.back();B.pop_back();seen++;put(x);int z=l;
            for(int b:multi){if(!indep(P[i0].data(),&T[b*t])&&(!kind||!indep(P[i1].data(),&T[b*t])))if(++z>=loc)break;}if(z<loc){loc=z;lx=x;}}}
        copy(sv0.begin(),sv0.end(),P[i0].begin()+j*m);if(kind)copy(sv1.begin(),sv1.end(),P[i1].begin()+j*m);}
      if(lx<0)continue;int dl=loc+cst-old;if(dl<bd){bd=dl;bi=i0;bj=j;bx=lx;bk=kind;}}
    if(bi<0)continue;
    {int i0=bi,i1=bk?bi+1:-1;V x0=vec(bk,i0,bj,bx);setx(i0,bj,x0);if(bk){V x1=vec(bk,i1,bj,bx);setx(i1,bj,x1);tbh[bi/2][bj]=mv+tabu+ri(tabu+1);}else tb[bi][bj]=mv+tabu+ri(tabu+1);
      for(int rw:{i0,i1}){if(rw<0)continue;u16 bt=1<<rw;for(int b:LJ[bj]){bool f=!indep(P[rw].data(),&T[b*t]);if(f)un[b]|=bt;else un[b]&=~bt;}}
      for(int b:LJ[bj]){if(un[b]==full)addU(b);else delU(b);}}
    if(U.size()<best){best=U.size();lastimp=mv;BP=P;if(getenv("VERB"))printf(" mv=%ld best=%zu %.1fs\n",mv,best,(clock()-t0)/CLOCKS_PER_SEC),fflush(stdout);}
  }
  vector<int> keep;for(int b=0;b<k;b++)if(!dropped[b])keep.push_back(b);int kk=keep.size();
  auto wr=[&](const string&f,const vector<vector<V>>&Q){FILE*h=fopen(f.c_str(),"w");for(int a=0;a<n;a++)for(int b=0;b<kk;b++){long z=0;for(int e=0;e<t;e++)z=z*q+Q[a][keep[b]][e];fprintf(h,"%ld%c",z,b==kk-1?'\n':' ');}fclose(h);};
  bool ok=U.empty();
  if(ok){ // own check of the finished family: every t-set of kept columns, and the shared coordinates of every pair
    long bad=0;u8 x[8];for(int i=0;i<t;i++)x[i]=i;for(;;){u8 y[8];for(int i=0;i<t;i++)y[i]=keep[x[i]];bool cv=false;for(int i=0;i<n&&!cv;i++)cv=indep(P[i].data(),y);if(!cv)bad++;
      int i=t-1;while(i>=0&&x[i]==kk-t+i)i--;if(i<0)break;x[i]++;for(int j=i+1;j<t;j++)x[j]=x[j-1]+1;}
    for(int p=0;p<np;p++)for(int b=0;b<k;b++)for(int e=0;e<pd[p];e++)if(P[2*p][b][e]!=P[2*p+1][b][e])bad++;
    if(bad){printf("own check failed: %ld\n",bad);ok=false;}else wr(out,P);}
  else if(BP.size())wr(out+".best",BP);
  long N=(long)n*(pwq[t]-q)+q;for(int d:pd)N-=pwq[d]-q;
  printf("%s t=%d q=%d k=%d m=%d s=%d n=%d pairs=%s drop=%s N=%ld seed=%llu best=%zu sets=%d lastimp=%ld moves=%ld time=%.0fs\n",ok?"FOUND":"fail",t,q,kk,m,s,n,c>11?v[11]:"-",c>12?v[12]:"-",N,(unsigned long long)seed,best,nT,lastimp,done,(clock()-t0)/CLOCKS_PER_SEC);return ok?0:1;}
