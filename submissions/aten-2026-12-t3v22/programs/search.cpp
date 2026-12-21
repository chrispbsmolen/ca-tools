#include <cmath>
// Compile with -O3 -std=c++17. Indices in CLI/logs are one-based.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Row=array<int,12>;
struct Entry{Row a; int id,flex=0;};
using Matrix=vector<Entry>;
struct Triple{int i,j,k;};
vector<Triple> triples;
int code(const Row&a,Triple t){return (a[t.i]*22+a[t.j])*22+a[t.k];}
void save(const Matrix&a,string path){
 ofstream out(path);if(!out)throw runtime_error(path);
 for(auto&r:a)for(int j=0;j<12;j++)out<<r.a[j]<<(j==11?'\n':' ');
}
struct Opt{int q,n,x[3],v[3];};
struct Req{int begin,end,count=0,pos=-1;};
struct Move{int x=-1,val=-1,y=-1,w=-1;};
struct Engine{
 Matrix a; mt19937 rng; int rd(int n){return rng()%n;}
 vector<Req>req;vector<Opt>o;vector<int>miss;
 vector<vector<int>>touch; vector<int>tabu,z,weight;
 Engine(unsigned seed):rng(seed){}
 vector<int> analyze(bool init){
  vector<int> cost(a.size());vector<Row>u(a.size());
  for(auto t:triples){
   int count[10648]={};
   for(auto&r:a)count[code(r.a,t)]++;
   for(int x=0;x<(int)a.size();x++)if(count[code(a[x].a,t)]==1){
    cost[x]++;if(init)for(int j:{t.i,t.j,t.k})u[x][j]++;
   }
  }
  if(init)for(int x=0;x<(int)a.size();x++)for(int c=0;c<12;c++)if(u[x][c]<=10)a[x].flex|=1<<c;
  return cost;
 }
 void eraseMiss(int q){int p=req[q].pos;miss[p]=miss.back();req[miss[p]].pos=p;miss.pop_back();req[q].pos=-1;}
 void addMiss(int q){req[q].pos=miss.size();miss.push_back(q);}
 int mism(const Opt&b)const{
  int d=z[b.x[0]]!=b.v[0];if(b.n>1)d+=z[b.x[1]]!=b.v[1];if(b.n>2)d+=z[b.x[2]]!=b.v[2];return d;
 }
 void build(){
  req.clear();o.clear();miss.clear();z.clear();touch.clear();touch.resize(12*a.size());tabu.assign(touch.size(),-100000);
  for(auto&r:a)for(int i:r.a)z.push_back(i);
  vector<int> next(a.size());
  for(auto t:triples){
   int head[12167]; fill(head,head+12167,-1);
   for(int r=0;r<(int)a.size();r++){
    auto f=[&](int c){return (a[r].flex>>c&1)?22:a[r].a[c];};
    int h=(f(t.i)*23+f(t.j))*23+f(t.k);
    next[r]=head[h];head[h]=r;
   }
   for(int i=0;i<22;i++)for(int j=0;j<22;j++)for(int k=0;k<22;k++){
    if(head[(i*23+j)*23+k]!=-1)continue; // permanently satisfied
    int q=req.size();req.push_back({(int)o.size(),0});
    for(int mask=1;mask<8;mask++){
     int h=(((mask&1)?22:i)*23+((mask&2)?22:j))*23+((mask&4)?22:k);
     for(int r=head[h];r!=-1;r=next[r]){
      Opt b{};b.q=q;
      auto add=[&](int c,int v){int x=12*r+c;touch[x].push_back(o.size()); b.x[b.n]=x;b.v[b.n++]=v;};
      if(mask&1)add(t.i,i);
      if(mask&2)add(t.j,j);
      if(mask&4)add(t.k,k);
      req[q].count+=!mism(b);o.push_back(b);
     }
    }
    req[q].end=o.size();if(!req[q].count)addMiss(q);
   }
  }
 }
 void setval(int x,int v){
  for(int i:touch[x]){
   auto&b=o[i];if(mism(b)==0&&--req[b.q].count==0)addMiss(b.q);
  }
  z[x]=v;
  for(int i:touch[x]){
   auto&b=o[i];if(mism(b)==0&&req[b.q].count++==0)eraseMiss(b.q);
  }
 }
 int score(int x,int v){
  int gain=0;
  for(int i:touch[x]){
   auto&b=o[i];int count=req[b.q].count;
   if(count==1)gain-=(!mism(b))*weight[b.q];
   if(count==0){
    int old=z[x];z[x]=v;gain+=(!mism(b))*weight[b.q];z[x]=old;
   }
  }
  return gain;
 }
 void sync(){if(a.empty())return;for(size_t i=0;i<z.size();i++)a[i/12].a[i%12]=z[i];}
 // Focused repair. Compare moves across several open requirements.
 // Weights, weak tabu penalties, and short restarts diversify the walk.
 int focus(int steps,int mode,int pct){
  int best=miss.size(),ten=mode%100,fan=mode/100%10;
  vector<int>snap=z;
  weight.assign(req.size(),32);
  int recent=0;
  for(int it=1;it<=steps&&best;it++){
   if(it%2048==0)for(int &w:weight)w=(w+32)/2;
   if(mode>=1000&&it-recent>4096){
    for(int x=0;x<(int)z.size();x++)if(z[x]!=snap[x])setval(x,snap[x]);
    recent=it;
   }
   Move m;int hi=-9999999,raw=0,n=0;
   int sample=min(fan,(int)miss.size());
   int start=rd(miss.size());
   for(int a=0;a<sample;a++){
    int q=miss[(start+a)%miss.size()];auto&h=req[q];
    bool pairs=rd(100)<pct;
    for(int i=h.begin;i<h.end;i++){
     auto&b=o[i];Move p;int d=0;
     for(int j=0;j<b.n;j++)if(z[b.x[j]]!=b.v[j]){
      if(d++==0){p.x=b.x[j];p.val=b.v[j];}else{p.y=b.x[j];p.w=b.v[j];}
     }
     if(d>2||(d==2&&!pairs))continue;
     int g=score(p.x,p.val);
     if(d==2){
      int old=z[p.x];setval(p.x,p.val);g+=score(p.y,p.w);setval(p.x,old);
     }
     int value=g*64-(d-1)*90;
     if(tabu[p.x]>=it||(p.y>=0&&tabu[p.y]>=it))value-=2304;
     if(value>hi){m=p;hi=value;raw=g;n=1;}else if(value==hi&&rd(++n)==0)m=p;
    }
    if(hi>1900)break;
   }
   if(m.x<0)continue;
   if(raw<=0){
    if(mode>=2000)for(auto q:miss)weight[q]+=2;
    else weight[miss[start]]+=5;
   }
   setval(m.x,m.val);tabu[m.x]=it+ten;
   if(m.y>=0){setval(m.y,m.w);tabu[m.y]=it+ten;}
   if((int)miss.size()<best){
    recent=it;best=miss.size();snap=z;if(!best){sync();return it;}
   }else if((int)miss.size()==best&&rd(50)==0)snap=z;
  }
  z=snap;sync();return -best;
 }
 // Modify tie-breaking with a secondary reward for alternate witnesses.
 // Sum-product estimates on the reduced requirements. Use only as a
 // tie-break or bias. Coverage is still accounted for by the integer state.
 vector<array<int,23>> bias;
 void messages(int strength){
  struct Link{int x,v; double p=0.05,ratio=1;};
  struct Hub{array<double,23> h;vector<int> inc;vector<int> vals;};
  vector<Hub> hub;vector<Link> link;vector<int> id(z.size(),-1),active;
  bias.resize(z.size());
  for(auto&b:o)for(int j=0;j<b.n;j++){
   int x=b.x[j],v=b.v[j];
   if(id[x]==-1){id[x]=hub.size();active.push_back(x);hub.emplace_back();bias[x].fill(0);}
   auto&u=hub[id[x]];u.inc.push_back(link.size());
   if(find(u.vals.begin(),u.vals.end(),v)==u.vals.end())u.vals.push_back(v);
   link.push_back({x,v});
  }
  vector<double>prod(o.size());
  for(int t=0;t<65;t++){
   int a=0;
   for(auto&h:req){
    int start=a;double no=1.0-exp(-min(10.0,3.0+t/5.0));
    for(int i=h.begin;i<h.end;i++){
     double f=1;
     for(int j=0;j<o[i].n;j++)f*=link[a++].p;
     prod[i]=f;no*=1-f;
    }
    a=start;
    for(int i=h.begin;i<h.end;i++){
     double d=no/(1-prod[i]-no);
     for(int j=0;j<o[i].n;j++){
      auto&l=link[a++];l.ratio=1+prod[i]/l.p*d;
     }
    }
   }
   for(auto&u:hub){
    for(int v:u.vals)u.h[v]=1;
    for(int i:u.inc)u.h[link[i].v]*=link[i].ratio;
    double sum=0;for(int v:u.vals)sum+=u.h[v];
    for(int i:u.inc){
     auto&l=link[i];double p=u.h[l.v]/l.ratio;
     double target=p/(max(0.0,sum-u.h[l.v])+p);
     l.p=min(0.999999,max(0.000001,0.55*l.p+0.45*target));
    }
   }
  }
  for(int x:active){
   auto&u=hub[id[x]];double sum=0;for(int v:u.vals)sum+=u.h[v];
   for(int v:u.vals)bias[x][v]=(int)round(strength*log(1+100*u.h[v]/sum));
  }
 }
 int extra=0;
 int diverse(int x,int v){
  int gain=0,old=z[x];if(!bias.empty())gain+=bias[x][v]-bias[x][old];
  for(int i:touch[x]){
   auto&b=o[i];int count=req[b.q].count;
   if(!mism(b))gain-=count==1?weight[b.q]:(count==2?extra:extra/3);
   else{
    z[x]=v;
    if(!mism(b))gain+=!count?weight[b.q]:(count==1?extra:extra/3);
    z[x]=old;
   }
  }
  return gain;
 }
 int diversify(int steps,int mode,int pct){
  int best=miss.size(),ten=mode%100;
  vector<int>snap=z;weight.assign(req.size(),100);
  int mark=0;extra=(mode/100)%100;
  int vmode=mode/10000;
  if(vmode>=5){messages(extra);extra=0;vmode-=4;}
  for(int it=1;it<=steps&&best;it++){
   if(it%4096==0)for(int &w:weight)w=(w+100)/2;
   if(vmode>=2&&(it-mark>16000||(int)miss.size()>best+18)){
    for(int x=0;x<(int)z.size();x++)if(z[x]!=snap[x])setval(x,snap[x]);
    mark=it;
   }
   int q=miss[rd(miss.size())];auto&h=req[q];
   Move m;int hi=-9999999,n=0;
   bool pairs=rd(100)<pct;
   for(int i=h.begin;i<h.end;i++){
    auto&b=o[i];Move p;int d=0;
    for(int j=0;j<b.n;j++)if(z[b.x[j]]!=b.v[j]){
     if(d++==0){p.x=b.x[j];p.val=b.v[j];}else{p.y=b.x[j];p.w=b.v[j];}
    }
    if(d>2||(d==2&&!pairs))continue;
    int g=diverse(p.x,p.val);
    if(d==2){
     int old=z[p.x];setval(p.x,p.val);g+=diverse(p.y,p.w);setval(p.x,old);
    }
    if(tabu[p.x]>=it||(p.y>=0&&tabu[p.y]>=it))g-=vmode==3?98:1000;
    if(g>hi){m=p;hi=g;n=1;}else if(g==hi&&rd(++n)==0)m=p;
   }
   if(m.x<0)continue;
   if(hi<=0)weight[q]+=vmode==4?3:20;
   setval(m.x,m.val);tabu[m.x]=it+ten;
   if(m.y>=0){setval(m.y,m.w);tabu[m.y]=it+ten;}
   if((int)miss.size()<best){mark=it;best=miss.size();snap=z;if(!best){sync();return it;}}
   else if((int)miss.size()==best&&rd(50)==0)snap=z;
  }
  z=snap;sync();return -best;
 }
 int solve(int steps,int tenure,int multi){
  if(tenure<=-10000)return diversify(steps,-tenure,multi);
  if(tenure<=-100)return focus(steps,-tenure,multi);
  bool weighted=tenure<0;tenure=abs(tenure);weight.assign(req.size(),5);
  int best=miss.size();vector<int>snap=z;
  for(int it=1;it<=steps&&best;it++){
   int q=miss[rd(miss.size())];
   if(weighted && it%10000==0)for(int &w:weight)w=(w+5)/2;
   int hi=-9999,n=0;Move m;
   auto&h=req[q];
   bool pairs=multi>0&&rd(100)<multi;
   for(int i=h.begin;i<h.end;i++){
    auto&b=o[i];Move p;int d=0;
    for(int j=0;j<b.n;j++)if(z[b.x[j]]!=b.v[j]){
     if(d++==0){p.x=b.x[j];p.val=b.v[j];}else{p.y=b.x[j];p.w=b.v[j];}
    }
    if(d>2||(d==2&&!pairs))continue;
    int g=score(p.x,p.val);
    if(d==2){
     int old=z[p.x];setval(p.x,p.val);g+=score(p.y,p.w);setval(p.x,old);
    }
    if((weighted||(int)miss.size()-g/5>=best)&&(tabu[p.x]>=it||(p.y>=0&&tabu[p.y]>=it)))g-=1000;
    if(g>hi){m=p;hi=g;n=1;}else if(g==hi&&rd(++n)==0)m=p;
   }
   if(m.x<0){if(!multi)break;continue;}
   if(weighted&&hi<=0)weight[q]++;
   setval(m.x,m.val);tabu[m.x]=it+tenure;
   if(m.y>=0){setval(m.y,m.w);tabu[m.y]=it+tenure;}
   if((int)miss.size()<best){best=miss.size();snap=z;if(!best){sync();return it;}}
  }
  z=snap;sync();return -best;
 }
};
int main(int argc,char**argv){
 if(argc!=11){cerr<<"search input out_prefix drop1 drop2 seed steps tenure pair_percent trials rank_pool\n";return 1;}
 for(int i=0;i<12;i++)for(int j=i+1;j<12;j++)for(int k=j+1;k<12;k++)triples.push_back({i,j,k});
 auto start=chrono::steady_clock::now(); auto now=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
 ifstream in(argv[1]);string prefix=argv[2];int d1=atoi(argv[3]),d2=atoi(argv[4]),seed=atoi(argv[5]),steps=atoi(argv[6]),tenure=atoi(argv[7]),multi=atoi(argv[8]),trials=atoi(argv[9]),pool=atoi(argv[10]);
 Engine e(seed); int first;
 while(in>>first){Entry r{};r.id=e.a.size()+1;int j=0;
  for(int c=1;c<=(d1?14:12);c++){int val=first;if(c>1)in>>val;if(c!=d1&&c!=d2)r.a[j++]=val;}e.a.push_back(r);}
 assert(d1?e.a.size()==12097:e.a.size()>=10648);
 auto cost=e.analyze(true);
 int record=999;vector<int>order;
 cout<<"#";for(int i=0;i<argc;i++)cout<<" "<<argv[i];cout<<"\ntrial,N,source_row,loss,holes,req,options,steps_to_feasible,best_remaining,seconds"<<endl;
 for(int trial=0;trial<trials;trial++){
  if(order.empty()){
   order.resize(cost.size());iota(order.begin(),order.end(),0);
   for(int j=order.size()-1;j>0;j--)swap(order[j],order[e.rd(j+1)]);
   stable_sort(order.begin(),order.end(),[&](int i,int j){return cost[i]<cost[j];});
   order.resize(min(pool,(int)order.size()));reverse(order.begin(),order.end());
  }
  int x=order.back();order.pop_back();auto prev=e.a;
  e.a.erase(e.a.begin()+x);e.build();
  int before=e.miss.size();assert(before==cost[x]);
  int s=e.solve(steps,tenure,multi);
  cout<<trial<<","<<e.a.size()<<","<<prev[x].id<<","<<cost[x]<<","<<before<<","<<e.req.size()<<","<<e.o.size()<<","<<max(s,0)<<","<<max(-s,0)<<","<<now()<<endl;
  if(s>=0){
   save(e.a,prefix+to_string(e.a.size())+".txt");order.clear();cost=e.analyze(false);record=999;
  }else{
   if(-s<record){record=-s;save(e.a,prefix+"failed.txt");}
   e.a=std::move(prev);
  }
 }
 return 0;
}
