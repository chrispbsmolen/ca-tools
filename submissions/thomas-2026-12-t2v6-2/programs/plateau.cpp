// Alternative near-record repair: walk exact zero-loss plateaus, interleave targeted repair.
#define main old_main
#include "engine.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=6){cerr<<"usage: plateau N k v steps seed\n";return 2;}
 int n=stoi(argv[1]),k=stoi(argv[2]),v=stoi(argv[3]),steps=stoi(argv[4]);mt19937_64 rng(stoull(argv[5]));
 if(n<1||n>128||k<2||k>128||v<2||v>16||steps<1)return 2;
 auto rnd=[&](int n){return int(rng()%uint64_t(n));};
 vector<vector<int>> rows(n,vector<int>(k));for(auto &row:rows)for(int &x:row)if(!(cin>>x)||x<0||x>=v)return 2;
 Engine s(rows,v);int best=int(s.missing.size()),used=0,last=0;auto bestrows=s.a;
 struct Move{int d,r,c,val;};
 for(int it=0;it<steps&&!s.missing.empty();it++){
   used=it+1;auto q=s.tuples[s.missing[rnd(int(s.missing.size()))]];
   vector<Move> choices;
   auto gather=[&](int c,int val,int other,int oval){
    for(int r=0;r<n;r++)if(s.a[r][other]==oval&&s.a[r][c]!=val)choices.push_back({s.delta(r,c,val),r,c,val});
   };gather(q.a,q.x,q.b,q.y);gather(q.b,q.y,q.a,q.x);
   int minD=999,ties=0;Move selected{0,0,0,s.a[0][0]};
   for(auto x:choices){if(x.d<minD){minD=x.d;selected=x;ties=1;}else if(x.d==minD&&rnd(++ties)==0)selected=x;}
   if(minD>=0&&rnd(100)<75){
    // Search for a neutral change anywhere, which need not repair the current gap.
    bool moved=false;int attempts=(s.missing.size()<=2?160:40);
    for(int z=0;z<attempts;z++){
      int r=rnd(n),c=rnd(k),val=rnd(v);if(val==s.a[r][c])continue;
      int d=s.delta(r,c,val);
      if(d<=0 && s.tabu[s.ti(r,c,val)]<=it){selected={d,r,c,val};moved=true;break;}
    }
    if(!moved && minD>0 && rnd(100)<80)continue;
   }
   int old=s.a[selected.r][selected.c];s.change(selected.r,selected.c,selected.val);s.tabu[s.ti(selected.r,selected.c,old)]=it+10+rnd(30);
   if(int(s.missing.size())<best){best=s.missing.size();bestrows=s.a;last=it;}
   if(it-last>10000&&it%10000==0){
    s=Engine(bestrows,v);for(int z=0;z<3;z++)s.change(rnd(n),rnd(k),rnd(v));
   }
 }
 cout<<best<<" "<<used<<"\n";for(auto& row:bestrows)for(int c=0;c<k;c++)cout<<row[c]<<(c+1==k?'\n':' ');
}
