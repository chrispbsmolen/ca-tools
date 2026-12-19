// SoupLabs Discovery: fast focused tabu search. Independent Python checker is mandatory.
#include <algorithm>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <limits>
#include <random>
#include <tuple>
#include <vector>
using namespace std;
using U=std::bitset<128>;
struct Engine {
    int n,k,v;
    vector<vector<int>> a;
    vector<vector<U>> m;
    vector<int> missing,pos;
    vector<int> tabu,weight;
    struct Tuple{int a,b,x,y;}; vector<Tuple> tuples;
    int idx(int a,int b,int x,int y) const {
        if(a>b){swap(a,b);swap(x,y);}
        return ((a*k+b)*v+x)*v+y;
    }
    void add(int q){if(pos[q]<0){pos[q]=int(missing.size());missing.push_back(q);}}
    void remove(int q){int p=pos[q];if(p>=0){int last=missing.back();missing[p]=last;pos[last]=p;missing.pop_back();pos[q]=-1;}}
    Engine(vector<vector<int>> rows,int alphabet):n(int(rows.size())),k(int(rows[0].size())),v(alphabet),a(rows),m(k,vector<U>(v)),pos(k*k*v*v,-1),tabu(n*k*v,-1),weight(k*k*v*v,1),tuples(k*k*v*v){
        for(int r=0;r<n;r++)for(int c=0;c<k;c++)m[c][a[r][c]]|=U(1)<<r;
        for(int c=0;c<k;c++)for(int j=c+1;j<k;j++)for(int x=0;x<v;x++)for(int y=0;y<v;y++){
            int q=idx(c,j,x,y);tuples[q]={c,j,x,y};if((m[c][x]&m[j][y]).none())add(q);
        }
    }
    int delta(int r,int c,int val) const{
        int old=a[r][c];if(val==old)return 0; U bit=U(1)<<r,om=m[c][old],nm=m[c][val];int d=0;
        for(int j=0;j<k;j++)if(j!=c){U b=m[j][a[r][j]]; d+=((om&b)==bit)-((nm&b).none());}
        return d;
    }
    int weighted(int r,int c,int val)const{
        int old=a[r][c];if(val==old)return 0; U bit=U(1)<<r,om=m[c][old],nm=m[c][val];int d=0;
        for(int j=0;j<k;j++)if(j!=c){
            int x=a[r][j];U b=m[j][x];
            if((om&b)==bit)d+=weight[idx(c,j,old,x)];
            if((nm&b).none())d-=weight[idx(c,j,val,x)];
        }
        return d;
    }
    void change(int r,int c,int val){
        int old=a[r][c];if(val==old)return;U bit=U(1)<<r,om=m[c][old],nm=m[c][val];
        for(int j=0;j<k;j++)if(j!=c){
            int x=a[r][j];U b=m[j][x];
            if((om&b)==bit)add(idx(c,j,old,x));
            if((nm&b).none())remove(idx(c,j,val,x));
        }
        m[c][old]^=bit;m[c][val]|=bit;a[r][c]=val;
    }
    int ti(int r,int c,int x)const{return (r*k+c)*v+x;}
};
int main(int argc,char**argv){
    if(argc!=7){cerr<<"usage: engine N k v steps seed fixed_cols; array on stdin\n";return 2;}
    int n=stoi(argv[1]),k=stoi(argv[2]),v=stoi(argv[3]),steps=stoi(argv[4]),fixed=stoi(argv[6]);
    if(n<1||n>128||k<2||k>128||v<2||v>16||steps<1||fixed<0||fixed>=k)return 2;
    mt19937_64 rng(stoull(argv[5]));
    auto rnd=[&](int n){return int(rng()%uint64_t(n));};
    vector<vector<int>> rows(n,vector<int>(k));
    for(auto& row:rows)for(int& x:row)if(!(cin>>x)||x<0||x>=v)return 2;
    Engine s(rows,v);int best=int(s.missing.size()),last=0,used=0;auto bestrows=s.a;
    struct Move{int d,r,c,val;};
    for(int it=0;it<steps&&!s.missing.empty();it++){
        used=it+1;int fc=(it<steps/3?fixed:0);
        auto q=s.tuples[s.missing[rnd(int(s.missing.size()))]];
        vector<Move> choices;choices.reserve(2*n);
        auto gather=[&](int c,int val,int other,int oval){
            if(c<fc)return;
            for(int r=0;r<n;r++)if(s.a[r][other]==oval&&s.a[r][c]!=val){
                int d=s.delta(r,c,val);
                if(s.tabu[s.ti(r,c,val)]<=it||int(s.missing.size())+d<best)choices.push_back({s.weighted(r,c,val),r,c,val});
            }
        };
        gather(q.a,q.x,q.b,q.y);gather(q.b,q.y,q.a,q.x);
        Move move{0,rnd(n),fc+rnd(k-fc),rnd(v)};
        if(!choices.empty()){
            if(rnd(1000)<35 || (it-last>2500 && rnd(100)<12))move=choices[rnd(int(choices.size()))];
            else{
                int low=numeric_limits<int>::max(),ties=0;
                for(auto x:choices)if(x.d<low){low=x.d;ties=1;move=x;}else if(x.d==low&&rnd(++ties)==0)move=x;
            }
        }
        int old=s.a[move.r][move.c];s.change(move.r,move.c,move.val);
        s.tabu[s.ti(move.r,move.c,old)]=it+6+rnd(20);
        if(int(s.missing.size())<best){best=int(s.missing.size());bestrows=s.a;last=it;}
        // Escape stubborn basins with controlled perturbations, retaining the global best.
        if(it-last>300 && it%200==0){
            for(int q:s.missing)s.weight[q]=min(20,s.weight[q]+1);
        }
        if(it-last>18000 && it%12000==0){
            s=Engine(bestrows,v);
            for(int z=0;z<max(2,k/2);z++)s.change(rnd(n),fc+rnd(k-fc),rnd(v));
        }
    }
    cout<<best<<" "<<used<<"\n";
    for(auto& row:bestrows){for(int c=0;c<k;c++)cout<<row[c]<<(c+1==k?'\n':' ');}
}
