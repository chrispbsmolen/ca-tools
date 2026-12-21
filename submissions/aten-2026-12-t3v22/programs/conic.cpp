#define CIRCLE
// A second family of orthogonal arrays on the 24 points of the unit circle over F_23.
#include "orbits.cpp"
#include <set>
struct Circle:Poly{
 int m,sign,phase,code;
 vector<int> first,len;
 vector<Row>var,mul;
 Circle(int M,int S,int P,int F,int seed):Poly(seed),m(M),sign(S),phase(P),code(F){
  int X[24]={1},Y[24]={0};
  for(int j=1;j<24;j++){
   X[j]=(4*X[j-1]+13*Y[j-1])%23;Y[j]=(10*X[j-1]+4*Y[j-1])%23;
  }
  int x[12],y[12],off[12];
  int l=12/m;
  for(int j=l-1;j>=0;j--){
   int h=P%(m==2?16:10),f=j?F%23:1;P/=(m==2?16:10);F/=23;
   for(int i=0;i<m;i++){
    x[m*j+i]=X[h+i*24/m];y[m*j+i]=Y[h+i*24/m];off[m*j+i]=f*(i%2?sign:1);
   }
  }
  auto shift=[&](int j,int t){return j-j%m+(j+t)%m;};
  int seen[12167]={};
  for(int id=0;id<12167;id++)if(!seen[id]){
   int a=id/529,b=id/23%23,c=id%23;
   int u=classes.size();classes.push_back({id,0,{}});first.push_back(raw.size());
   for(int t=0;t<m;t++){
    int h=t*24/m,s=t%2?sign:1;
    int aa=(s*a+23)%23,bb=(s*(b*X[h]-c*Y[h])+23*50)%23,cc=(s*(b*Y[h]+c*X[h])+23*50)%23;
    int key=aa*529+bb*23+cc;
    if(seen[key]){assert(id==key);break;}
    seen[key]=1;
    Row v;
    for(int j=0;j<12;j++)v[j]=(23+aa+bb*x[j]+cc*y[j]-off[j])%23;
    if(!t)classes.back().roots=count(v.begin(),v.end(),0);
    raw.push_back(v);orbit.push_back(u);rot.push_back(t);
   }
   int size=(int)raw.size()-first[u];len.push_back(size);
   for(int t=0;t<size;t++){
    Row w,s;
    for(int j=0;j<12;j++){
     int r=shift(j,m-t),base=r-r%m+(r%m)%size;
     int distance=(j+m-base)%m;
     w[j]=12*u+base;s[j]=(distance%2&&sign<0)?22:1;
     assert(raw[first[u]+t][j]==raw[first[u]][base]*s[j]%23);
    }
    var.push_back(w);mul.push_back(s);
   }
   if(classes[u].roots>=3)choices.push_back(u);
  }
  assert(raw.size()==12167);
  for(auto t:triples){
   int col[3]={t.i,t.j,t.k};
   int head[12167];fill(head,head+12167,-1);int next[12167];
   for(int r=0;r<12167;r++){
    int h=(raw[r][t.i]*23+raw[r][t.j])*23+raw[r][t.k];next[r]=head[h];head[h]=r;
   }
   auto add=[&](int u){
    int rep=first[u];Row a=raw[rep];
    for(int j:col)if(!a[j])return;
    for(int s=len[u];s<m;s+=len[u]){
     int v=0,w=0;
     for(int j:col){v|=1<<j;w|=1<<shift(j,s);}
     if(w<v)return;
    }
    Need need;
    for(int mask=1;mask<8;mask++){
     int h=0;for(int j=0;j<3;j++)h=h*23+((mask>>j&1)?0:a[col[j]]);
     for(int r=head[h];r!=-1;r=next[r]){
      Opt b{};bool ok=true;
      for(int j=0;j<3;j++)if(mask>>j&1){
       int c=col[j],idx=var[r][c],val=a[c]*mul[r][c]%23;
       int k=0;while(k<b.n&&b.x[k]!=idx)k++;
       if(k<b.n){if(b.v[k]!=val)ok=false;}
       else{b.x[b.n]=idx;b.v[b.n++]=val;}
      }
      if(ok)need.options.push_back({orbit[r],b});
     }
    }
    classes[u].needs.push_back(need);
   };
   for(int u:choices)add(u);
  }
  e.touch.resize(12*classes.size());
 }
 Matrix expand(){
  Matrix a;
  for(int r=0;r<12167;r++)if(!omit[orbit[r]]){
   Entry b{};b.id=r;
   for(int j=0;j<12;j++)b.a[j]=(raw[r][j]?raw[r][j]:e.z[var[r][j]]*mul[r][j]%23)-1;
   a.push_back(b);
  }
  return a;
 }
};
#ifndef RESTART_CIRCLE
int main(int argc,char**argv){
 if(argc!=12&&argc!=13){cerr<<"conic prefix m sign phase code seed n_removed steps tenure pair_percent trials [orbit_list_file]\n";return 1;}
 for(int i=0;i<12;i++)for(int j=i+1;j<12;j++)for(int k=j+1;k<12;k++)triples.push_back({i,j,k});
 auto start=chrono::steady_clock::now();string prefix=argv[1];
 int m=atoi(argv[2]),sign=atoi(argv[3]),phase=atoi(argv[4]),code=atoi(argv[5]),seed=atoi(argv[6]),n=atoi(argv[7]),steps=atoi(argv[8]),ten=atoi(argv[9]),pct=atoi(argv[10]),trials=atoi(argv[11]);
 Circle p(m,sign,phase,code,seed);
 cout<<"#";for(int i=0;i<argc;i++)cout<<" "<<argv[i];cout<<"\n# id/roots/length";
 for(int u:p.choices)cout<<" "<<u<<"/"<<p.classes[u].roots<<"/"<<p.len[u];
 cout<<"\ntrial,N,requirements,options,steps_to_feasible,best_remaining,seconds,omitted_orbits"<<endl;
 int best=99999;
 set<vector<int>> tried;
 for(int it=0;it<trials;it++){
  auto ch=p.choices;for(int j=ch.size()-1;j>0;j--)swap(ch[j],ch[p.e.rd(j+1)]);
  stable_sort(ch.begin(),ch.end(),[&](int i,int j){return p.classes[i].roots>p.classes[j].roots;});
  vector<int> omit;int rem=n;
  for(int u:ch)if(rem>=p.len[u]){omit.push_back(u);rem-=p.len[u];}
  if(rem)continue;
  sort(omit.begin(),omit.end());
  if(!tried.insert(omit).second&&tried.size()>30&&it<3*trials/4)continue;
  if(argc==13){
   ifstream list(argv[12]);omit.clear();int u;int rows=0;
   while(list>>u){omit.push_back(u);rows+=p.len.at(u);}
   assert(rows==n);
  }
  int s=p.run(omit,steps,ten,pct);
  int N=12167-n;
  if(-s<best){
   best=-s;cout<<it<<","<<N<<","<<p.e.req.size()<<","<<p.e.o.size()<<","<<max(0,s)<<","<<max(0,-s)<<","<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",";
   for(int u:omit)cout<<u<<" ";cout<<endl;
   if(argc==13&&s<0)save(p.expand(),prefix+"failed.txt");
   if(s>=0){save(p.expand(),prefix+to_string(N)+".txt");break;}
  }
 }
 cout<<"# end "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
 return 0;
}
#endif
