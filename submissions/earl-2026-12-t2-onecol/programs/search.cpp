// Focused tabu search for covering arrays, one thread.
// search OUTPREFIX t k v N seconds seed [START_FILE]
//  - START_FILE may have fewer rows or columns: the rest is filled at random.
//  - Each valid array is saved as OUTPREFIX_N.txt, then the least useful row is dropped and it goes on.
//  - Closest invalid state is kept in OUTPREFIX.state, and is resumed from if it exists.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <chrono>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
static uint64_t S[2];
static inline uint64_t rnd(){uint64_t a=S[0],b=S[1];S[0]=b;a^=a<<23;S[1]=a^b^(a>>17)^(b>>26);return S[1]+b;}
static inline unsigned rn(unsigned n){return (unsigned)(((rnd()>>32)*n)>>32);}
static int t,k,v,N; static vector<vector<uint8_t>> M;
struct Sub{int base,sc; uint8_t o[5]; int st[5];};
static vector<vector<Sub>> by; static vector<int> sets; // sets: t cols per set
static vector<uint16_t> cnt; static vector<int> pos,unc; static int VT;
static void addU(int x){pos[x]=(int)unc.size();unc.push_back(x);}
static void delU(int x){int p=pos[x],y=unc.back();unc[p]=y;pos[y]=p;unc.pop_back();pos[x]=-1;}
template<int T> static inline int part(const Sub&s,const uint8_t*r){int x=s.base;for(int i=0;i<T-1;i++)x+=r[s.o[i]]*s.st[i];return x;}
template<int T> static int delta(int r,int c,int b){const uint8_t*R=M[r].data();int a=R[c],d=0;const uint16_t*C=cnt.data();
  for(const Sub&s:by[c]){int p=part<T>(s,R);d+=(C[p+a*s.sc]==1)-(C[p+b*s.sc]==0);}return d;}
template<int T> static void apply(int r,int c,int b){uint8_t*R=M[r].data();int a=R[c];
  for(const Sub&s:by[c]){int p=part<T>(s,R);int x=p+a*s.sc,y=p+b*s.sc;if(--cnt[x]==0)addU(x);if(cnt[y]++==0)delU(y);}R[c]=b;}
static void build(){
  by.assign(k,{});sets.clear();VT=1;for(int i=0;i<t;i++)VT*=v;
  vector<int>s(t),st(t);for(int i=0;i<t;i++)s[i]=i;st[t-1]=1;for(int i=t-2;i>=0;i--)st[i]=st[i+1]*v;int n=0;
  for(;;){for(int i=0;i<t;i++){Sub u{};u.base=n*VT;u.sc=st[i];int q=0;for(int j=0;j<t;j++)if(j!=i){u.o[q]=s[j];u.st[q++]=st[j];}by[s[i]].push_back(u);sets.push_back(s[i]);}
    n++;int i=t-1;while(i>=0&&s[i]==k-t+i)i--;if(i<0)break;s[i]++;for(int j=i+1;j<t;j++)s[j]=s[j-1]+1;}
}
static int code(int n,const uint8_t*r){int x=0;for(int i=0;i<t;i++)x=x*v+r[sets[n*t+i]];return n*VT+x;}
static void recount(){int n=sets.size()/t;cnt.assign((size_t)n*VT,0);pos.assign(cnt.size(),-1);unc.clear();
  for(auto&r:M)for(int i=0;i<n;i++)cnt[code(i,r.data())]++;for(size_t i=0;i<cnt.size();i++)if(!cnt[i])addU(i);}
static void save(const string&f,const vector<vector<uint8_t>>&A){string tmp=f+".tmp";{ofstream o(tmp,ios::binary);for(auto&r:A)for(size_t j=0;j<r.size();j++)o<<int(r[j])<<(j+1<r.size()?' ':'\n');}remove(f.c_str());rename(tmp.c_str(),f.c_str());}
static vector<vector<uint8_t>> load(const string&f){vector<vector<uint8_t>>A;ifstream i(f);string l;while(getline(i,l)){istringstream s(l);vector<uint8_t>r;string w;while(s>>w)r.push_back(isdigit((unsigned char)w[0])?atoi(w.c_str())%v:rn(v));if(r.size())A.push_back(r);}return A;}
static void dropRow(){int n=sets.size()/t,b=-1;long bl=1L<<30;int ties=0;for(size_t r=0;r<M.size();r++){long l=0;for(int i=0;i<n;i++)l+=cnt[code(i,M[r].data())]==1;if(l<bl){bl=l;b=r;ties=1;}else if(l==bl&&rn(++ties)==0)b=r;}M.erase(M.begin()+b);}
template<int T> static void run(const string&out,double secs){
  auto t0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  while((int)M.size()>N)dropRow(),recount();
  vector<long long> tabu;long long it=0;size_t best=1<<30;auto bestM=M;double lastSave=0;
  auto reset=[&]{tabu.assign(M.size()*k,0);best=unc.size();bestM=M;};reset();
  printf("start N=%zu uncovered=%zu\n",M.size(),unc.size());fflush(stdout);
  struct C{int r,c,b;};vector<C>cd;
  for(;;){
    if(unc.empty()){N=M.size();save(out+"_"+to_string(N)+".txt",M);printf("FOUND N=%d at %.1fs\n",N,el());fflush(stdout);dropRow();recount();reset();continue;}
    if((it&255)==0){double e=el();if(e>secs)break;if(e-lastSave>60){lastSave=e;save(out+".state",bestM);printf("t=%.0f N=%zu now=%zu best=%zu it=%lld\n",e,M.size(),unc.size(),best,it);fflush(stdout);}}
    it++;int x=unc[rn(unc.size())],n=x/VT,y=x%VT;int val[6];for(int i=T-1;i>=0;i--){val[i]=y%v;y/=v;}
    const int*sc=&sets[n*T];int md=99;cd.clear();
    for(int r=0;r<(int)M.size();r++){int d=0;for(int i=0;i<T;i++)d+=M[r][sc[i]]!=val[i];if(d<md){md=d;cd.clear();}if(d==md)for(int i=0;i<T;i++)if(M[r][sc[i]]!=val[i])cd.push_back({r,sc[i],val[i]});}
    int bd=1<<30,ties=0;C pick=cd[rn(cd.size())];
    for(auto&q:cd){int d=delta<T>(q.r,q.c,q.b);if(tabu[q.r*k+q.c]>it&&(long)unc.size()+d>=(long)best)continue;if(d<bd){bd=d;pick=q;ties=1;}else if(d==bd&&rn(++ties)==0)pick=q;}
    apply<T>(pick.r,pick.c,pick.b);tabu[pick.r*k+pick.c]=it+1+rn(10);
    if(unc.size()<best){best=unc.size();bestM=M;}
  }
  if(best)save(out+".state",bestM);
  printf("end N=%zu best=%zu it=%lld\n",M.size(),best,it);
}
int main(int c,char**a){
  if(c<8){puts("usage: search OUT t k v N seconds seed [START]");return 2;}
#ifdef _WIN32
  SetPriorityClass(GetCurrentProcess(),IDLE_PRIORITY_CLASS);
#endif
  string out=a[1];t=atoi(a[2]);k=atoi(a[3]);v=atoi(a[4]);N=atoi(a[5]);double secs=atof(a[6]);uint64_t s=strtoull(a[7],0,10);
  S[0]=s*0x9E3779B97F4A7C15ull+1;S[1]=s^0xD1B54A32D192ED03ull;for(int i=0;i<20;i++)rnd();
  if(t<2||t>6||k<t||v<2){puts("bad parameters");return 2;}
  auto st=load(out+".state");if(st.size())M=st;else if(c>8){M=load(a[8]);if(M.empty()){puts("cannot read start file");return 2;}}
  for(auto&r:M){r.resize(min<size_t>(r.size(),k));while((int)r.size()<k)r.push_back(rn(v));}
  while((int)M.size()<N){vector<uint8_t>r(k);for(auto&z:r)z=rn(v);M.push_back(r);}
  build();recount();
  switch(t){case 2:run<2>(out,secs);break;case 3:run<3>(out,secs);break;case 4:run<4>(out,secs);break;case 5:run<5>(out,secs);break;case 6:run<6>(out,secs);}
}
