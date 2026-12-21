// Cyclic symmetry on 11 columns and one fixed column. Reuse the repair engine.
#define main projection_main
#include "search.cpp"
#undef main
#include <sstream>
#include <utility>
int pw(int x,int n){int r=1;for(int i=0;i<n;i++)r=r*x%23;return r;}
struct Item{int row;Opt b;};
struct Need{vector<Item>options;};
struct Orbit{int abc,roots; vector<Need> needs;};
struct Poly{
 int d; Engine e; vector<Orbit> classes;vector<Row> raw;
 vector<int> orbit, rot, scale; vector<int> choices;
 Poly(int S):d(0),e(S){}
 Poly(int D,int S):d(D),e(S){
  vector<int> seen(12167);
  for(int id=0;id<12167;id++){
   if(seen[id])continue;
   int a=id/529,b=id/23%23,c=id%23;
   int index=classes.size();classes.push_back({id,0,{}});
   for(int t=0;t<(id?11:1);t++){
    int g=pw(2,t);
    int aa=a*pw(g,d)%23, bb=b*pw(g,d-1)%23, cc=c*pw(g,d-2)%23;
    seen[aa*529+bb*23+cc]=1;
    Row r;
    for(int j=0;j<12;j++){
     int x=j==11?0:pw(2,j);
     r[j]=(aa+bb*x+cc*x*x+23-pw(x,d))%23;
    }
    if(!t)classes.back().roots=count(r.begin(),r.end(),0);
    orbit.push_back(index);rot.push_back(t);raw.push_back(r);scale.push_back(pw(g,d));
   }
  }
  assert(raw.size()==12167);
  for(int u=1;u<(int)classes.size();u++)if(classes[u].roots>=3)choices.push_back(u);
  if(choices.size()<10)throw runtime_error("not enough orbits");
  for(auto t:triples){
   int col[3]={t.i,t.j,t.k};
   if(t.i==11)continue;
   bool canonical=true;
   for(int s=1;s<11;s++){
    int v=0,w=0;
    for(int j:col){v|=1<<j;w|=1<<(j==11?11:(j+s)%11);}
    if(w<v)canonical=false;
   }
   int head[12167];fill(head,head+12167,-1);int next[12167];
   for(int r=1;r<12167;r++){
    int h=(raw[r][t.i]*23+raw[r][t.j])*23+raw[r][t.k];next[r]=head[h];head[h]=r;
   }
   auto add=[&](int u){
    int rep=u?11*u-10:0;
    Row a=raw[rep];
    for(int j:col)if(!a[j])return;
    Need need;
    for(int mask=1;mask<8;mask++){
     int h=0;for(int j=0;j<3;j++)h=h*23+((mask>>j&1)?0:a[col[j]]);
     for(int r=head[h];r!=-1;r=next[r]){
      Opt b{};
      for(int j=0;j<3;j++)if(mask>>j&1){
       int c=col[j];
       b.x[b.n]=12*orbit[r]+(c==11?11:(c+11-rot[r])%11);
       b.v[b.n++]=a[c]*pw(scale[r],21)%23;
      }
      need.options.push_back({orbit[r],b});
     }
    }
    classes[u].needs.push_back(need);
   };
   if(canonical)add(0);
   for(int u:choices)add(u);
  }
  e.touch.resize(12*classes.size());
 }
 vector<bool> omit;
 int run(const vector<int>&which,int steps,int ten,int pct){
  omit.assign(classes.size(),false);
  for(int u:which)omit[u]=true;
  e.o.clear();e.req.clear();e.miss.clear();
  for(auto&t:e.touch)t.clear();
  e.z.resize(e.touch.size());for(int&v:e.z)v=1+e.rd(22);
  e.tabu.assign(e.z.size(),-100000);
  for(int u:which)for(auto &need:classes[u].needs){
   int q=e.req.size();e.req.push_back({(int)e.o.size(),0});
   for(auto &item:need.options)if(!omit[item.row]){
    auto b=item.b;b.q=q;
    for(int j=0;j<b.n;j++)e.touch[b.x[j]].push_back(e.o.size());
    e.req[q].count+=!e.mism(b);e.o.push_back(b);
   }
   e.req[q].end=e.o.size();
   if(e.req[q].begin==e.req[q].end)return -9999;
   if(!e.req[q].count)e.addMiss(q);
  }
  return e.solve(steps,ten,pct);
 }
 Matrix expanded(){
  Matrix a;
  for(int r=1;r<12167;r++)if(!omit[orbit[r]]){
   Entry b{};b.id=r;
   for(int j=0;j<12;j++){
    int x=12*orbit[r]+(j==11?11:(j+11-rot[r])%11);
    b.a[j]=(raw[r][j]?raw[r][j]:e.z[x]*scale[r]%23)-1;
   }
   a.push_back(b);
  }
  return a;
 }
};
#ifndef CIRCLE
int main(int argc,char**argv){
 if(argc!=9){cerr<<"orbits prefix degree seed orbits_removed steps tenure pair_percent trials\n";return 1;}
 for(int i=0;i<12;i++)for(int j=i+1;j<12;j++)for(int k=j+1;k<12;k++)triples.push_back({i,j,k});
 auto start=chrono::steady_clock::now();string prefix=argv[1];
 int d=atoi(argv[2]),seed=atoi(argv[3]),n=atoi(argv[4]),steps=atoi(argv[5]),ten=atoi(argv[6]),pct=atoi(argv[7]),trials=atoi(argv[8]);
 Poly p(d,seed);
 cout<<"#";for(int i=0;i<argc;i++)cout<<" "<<argv[i];cout<<"\n# candidates";
 for(int u:p.choices)cout<<" "<<u<<"/"<<p.classes[u].roots;
 cout<<"\ntrial,N,d,requirements,options,steps_to_feasible,best_remaining,seconds,omitted_orbits"<<endl;
 int best=99999;
 for(int it=0;it<trials;it++){
  auto ch=p.choices;for(int j=ch.size()-1;j>0;j--)swap(ch[j],ch[p.e.rd(j+1)]);
  stable_sort(ch.begin(),ch.end(),[&](int i,int j){return p.classes[i].roots>p.classes[j].roots;});
  ch.resize(n);ch.push_back(0);sort(ch.begin(),ch.end());
  int s=p.run(ch,steps,ten,pct);
  int N=12166-11*n;
  if(-s<best){
   best=-s;cout<<it<<","<<N<<","<<d<<","<<p.e.req.size()<<","<<p.e.o.size()<<","<<max(0,s)<<","<<max(0,-s)<<","<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",";
   for(int u:ch)cout<<u<<" ";cout<<endl;
   if(s>=0){save(p.expanded(),prefix+to_string(N)+".txt");break;}
  }
 }
 cout<<"# end "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
 return 0;
}
#endif
