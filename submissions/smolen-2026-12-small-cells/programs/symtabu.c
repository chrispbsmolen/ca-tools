// symtabu: strength-2 covering arrays that are a Z_g-development of R base rows plus F free rows.
// Symbols 0..g-1 form the cyclic group Z_g, symbols g..v-1 are fixed. Base row b gives g rows (x -> x+h on group symbols, fixed kept).
// N = g*R + F. Tabu on single cells (base rows over all v symbols, free rows over all v symbols). Cost = uncovered pairs.
// usage: symtabu g v k R F seed LIMIT out.txt      LIMIT = a step count ending with n (e.g. 100000n), or seconds (a clock limit only aborts)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static uint64_t rs; static inline uint64_t rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
int g,v,k,R,F; int A[256][40]; int cnt[40][40][32][32]; long cost;
static inline int act(int x,int h){ return x<g? (x+h)%g : x; }
static inline void addrow(int*row,int mult,int sgn){ // a base row counts g developed rows; a free row counts once
  for(int c1=0;c1<k;c1++) for(int c2=c1+1;c2<k;c2++){ int x=row[c1], y=row[c2];
    if(mult==1){ int*p=&cnt[c1][c2][x][y]; if(sgn>0){ if(*p==0) cost--; (*p)++; } else { (*p)--; if(*p==0) cost++; } }
    else for(int h=0;h<g;h++){ int*p=&cnt[c1][c2][act(x,h)][act(y,h)]; if(sgn>0){ if(*p==0) cost--; (*p)++; } else { (*p)--; if(*p==0) cost++; } } } }
static inline void setcell(int r,int c,int val){ int mult= r<R? g:1; int old=A[r][c];
  for(int c2=0;c2<k;c2++){ if(c2==c) continue; int a=c<c2?c:c2, b=c<c2?c2:c; int y=A[r][c2];
    for(int h=0;h<(mult==1?1:g);h++){ int xo=mult==1?old:act(old,h), xn=mult==1?val:act(val,h), yy=mult==1?y:act(y,h);
      int*p= c<c2? &cnt[a][b][xo][yy] : &cnt[a][b][yy][xo]; (*p)--; if(*p==0) cost++;
      int*q= c<c2? &cnt[a][b][xn][yy] : &cnt[a][b][yy][xn]; if(*q==0) cost--; (*q)++; } }
  A[r][c]=val; }
int main(int argc,char**argv){
  g=atoi(argv[1]); v=atoi(argv[2]); k=atoi(argv[3]); R=atoi(argv[4]); F=atoi(argv[5]); rs=strtoull(argv[6],0,10)*2654435761ULL+88172645463325252ULL;
  double tlim=atof(argv[7]); long steplim=1L<<62; if(argv[7][strlen(argv[7])-1]=='n'){ steplim=atol(argv[7]); tlim=1e18; } const char*out=argv[8];
  int NR=R+F; clock_t t0=clock(); long steps=0, gbest=1L<<60; int restarts=0; static long tabu[256][40][32];
  while(1){ restarts++;
    for(int r=0;r<NR;r++) for(int c=0;c<k;c++) A[r][c]=rnd()%v;
    memset(cnt,0,sizeof cnt); cost=(long)k*(k-1)/2*v*v; for(int r=0;r<NR;r++) addrow(A[r],r<R?g:1,1);
    memset(tabu,0,sizeof tabu); long lbest=cost,last=0;
    for(long step=1;cost>0;step++){ steps++;
      if(steps>steplim) goto fin; if((steps&255)==0 && tlim<1e17 && (double)(clock()-t0)/CLOCKS_PER_SEC>tlim) goto fin;
      if(step-last>300000) break;
      long bc=1L<<60; int br=-1,bcc=-1,bv=-1,nb=0;
      for(int r=0;r<NR;r++) for(int c=0;c<k;c++){ int old=A[r][c];
        for(int val=0;val<v;val++){ if(val==old) continue;
          setcell(r,c,val); long cc=cost; setcell(r,c,old);
          if(tabu[r][c][val]>step && cc>=lbest) continue;
          if(cc<bc){ bc=cc; br=r; bcc=c; bv=val; nb=1; } else if(cc==bc){ nb++; if(rnd()%nb==0){ br=r; bcc=c; bv=val; } } } }
      if(br<0) continue; tabu[br][bcc][A[br][bcc]]=step+4+rnd()%10; setcell(br,bcc,bv);
      if(cost<lbest){ lbest=cost; last=step; } if(cost<gbest) gbest=cost; }
    if(cost==0) break; }
fin:
  printf("g=%d v=%d k=%d R=%d F=%d seed=%s: best=%ld restarts=%d steps=%ld time=%.1fs N=%d\n",g,v,k,R,F,argv[6],gbest,restarts,steps,(double)(clock()-t0)/CLOCKS_PER_SEC,g*R+F);
  if(cost==0){ FILE*o=fopen(out,"w"); for(int r=0;r<R;r++) for(int h=0;h<g;h++){ for(int c=0;c<k;c++) fprintf(o,"%d%s",act(A[r][c],h),c==k-1?"\n":" "); }
    for(int r=R;r<NR;r++){ for(int c=0;c<k;c++) fprintf(o,"%d%s",A[r][c],c==k-1?"\n":" "); } fclose(o); printf("FOUND -> %s\n",out); }
  return cost==0?0:1;
}
