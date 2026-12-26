// qdcov2: tabu search for a "covering quasi-difference matrix": k rows, m columns over an abelian group G (order g) and u fixed symbols.
// Row i has fixed symbol x (x < u) exactly once, at column u*i+x (entry -(x+1)). For every pair of rows the differences d_ic - d_jc over
// the columns where both are in G must contain every element of G at least once.
// Developing every column over G (fixed symbols kept) and adding a covering array on the fixed symbols gives a CA(g*m + h; 2, k, g + u),
// h = 1 for u = 1, h = 6 for u = 2 (k <= 10).
// usage: qdcov2 "g1,g2,.." u k m seed LIMIT out_matrix.txt     LIMIT = a step count ending with n (e.g. 5000000n), or seconds (a clock limit only aborts)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static uint64_t rs; static inline uint64_t rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
#define MK 40
#define MM 64
#define MG 64
int g, ninf, k, m, ord[8], nord; int sub_[MG][MG];
int d[MK][MM]; // -1 = INF
int cnt[MK][MK][MG]; long cost;
static inline void upd(int i,int j,int c,int sgn){ // pair (i,j), column c, both finite
  int a=i<j?i:j, b=i<j?j:i; int df=sub_[d[a][c]][d[b][c]]; int *p=&cnt[a][b][df];
  if(sgn>0){ if(*p==0) cost--; (*p)++; } else { (*p)--; if(*p==0) cost++; } }
int main(int argc,char**argv){
  char buf[256]; strcpy(buf,argv[1]); nord=0; for(char*t=strtok(buf,",");t;t=strtok(NULL,",")) ord[nord++]=atoi(t);
  g=1; for(int i=0;i<nord;i++) g*=ord[i];
  for(int x=0;x<g;x++) for(int y=0;y<g;y++){ int r=0,mul=1,xx=x,yy=y; for(int i=0;i<nord;i++){ int a=xx%ord[i], b=yy%ord[i]; r+=((a-b+ord[i])%ord[i])*mul; mul*=ord[i]; xx/=ord[i]; yy/=ord[i]; } sub_[x][y]=r; }
  ninf=atoi(argv[2]); k=atoi(argv[3]); m=atoi(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+88172645463325252ULL; double tlim=atof(argv[6]); long steplim=1L<<62; if(argv[6][strlen(argv[6])-1]=='n'){ steplim=atol(argv[6]); tlim=1e18; } const char*out=argv[7];
  clock_t t0=clock(); long best=1L<<60, steps=0; int restarts=0;
  static long tabu[MK][MM][MG];
  while(1){
    restarts++;
    for(int i=0;i<k;i++) for(int c=0;c<m;c++) d[i][c]= (c>=ninf*i && c<ninf*i+ninf)? -(c-ninf*i+1) : (int)(rnd()%g);
    memset(cnt,0,sizeof cnt); cost=(long)k*(k-1)/2*g;
    for(int i=0;i<k;i++) for(int j=i+1;j<k;j++) for(int c=0;c<m;c++) if(d[i][c]>=0&&d[j][c]>=0) upd(i,j,c,1);
    memset(tabu,0,sizeof tabu); long lbest=cost, lastimp=0;
    for(long step=1;cost>0;step++){
      steps++;
      if(steps>steplim) goto done; if((steps&1023)==0 && tlim<1e17 && (double)(clock()-t0)/CLOCKS_PER_SEC>tlim) goto done;
      if(step-lastimp>200000) break; // restart
      long bc=1L<<60; int bi=-1,bcc=-1,bv=-1,nb=0;
      for(int i=0;i<k;i++) for(int c=0;c<m;c++){ int old=d[i][c]; if(old<0) continue;
        for(int j=0;j<k;j++) if(j!=i&&d[j][c]>=0) upd(i,j,c,-1);
        long base=cost;
        for(int val=0;val<g;val++){ if(val==old) continue;
          d[i][c]=val; long cc=base;
          for(int j=0;j<k;j++) if(j!=i&&d[j][c]>=0){ int a=i<j?i:j,b=i<j?j:i; if(cnt[a][b][sub_[d[a][c]][d[b][c]]]==0) cc--; }
          // note: two different j never share a counter, so cc is exact
          if(tabu[i][c][val]>step && cc>=lbest) continue;
          if(cc<bc){ bc=cc; bi=i; bcc=c; bv=val; nb=1; } else if(cc==bc){ nb++; if(rnd()%nb==0){ bi=i; bcc=c; bv=val; } } }
        d[i][c]=old;
        for(int j=0;j<k;j++) if(j!=i&&d[j][c]>=0) upd(i,j,c,1);
      }
      if(bi<0) continue;
      int old=d[bi][bcc];
      for(int j=0;j<k;j++) if(j!=bi&&d[j][bcc]>=0) upd(bi,j,bcc,-1);
      d[bi][bcc]=bv;
      for(int j=0;j<k;j++) if(j!=bi&&d[j][bcc]>=0) upd(bi,j,bcc,1);
      tabu[bi][bcc][old]=step+3+rnd()%(k+3);
      if(cost<lbest){ lbest=cost; lastimp=step; }
      if(cost<best){ best=cost; }
    }
    if(cost==0) break;
    if(restarts%20==0){ fprintf(stderr,"[%s u=%d k=%d m=%d seed %s] restarts %d steps %ld best %ld %.0fs\n",argv[1],ninf,k,m,argv[5],restarts,steps,best,(double)(clock()-t0)/CLOCKS_PER_SEC); fflush(stderr); }
  }
done:
  printf("G=%s g=%d u=%d k=%d m=%d seed=%s: best=%ld restarts=%d steps=%ld time=%.1fs N=%d v=%d\n",argv[1],g,ninf,k,m,argv[5],best,restarts,steps,(double)(clock()-t0)/CLOCKS_PER_SEC,g*m+(ninf==1?1:ninf==2?6:0),g+ninf);
  if(cost==0){ FILE*f=fopen(out,"w"); fprintf(f,"# group %s ninf %d k %d m %d (entries: group element index, -(x+1) = fixed symbol x)\n",argv[1],ninf,k,m);
    for(int i=0;i<k;i++){ for(int c=0;c<m;c++) fprintf(f,"%d%s",d[i][c],c==m-1?"\n":" "); } fclose(f); printf("FOUND -> %s\n",out); }
  return cost==0?0:1;
}
