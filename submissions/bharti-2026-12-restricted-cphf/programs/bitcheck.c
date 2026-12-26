// bitcheck.c: complete check of a covering array CA(N;t,k,v), 3 <= t <= 6. Second, separate method: rows are split by the values in the first t-2 columns; inside each part every (column, value) gets the
// set of rows that carry it, stored as bits, and for the last two columns every pair of values must have a common row. Reads only the finished file; no structure of the array is assumed.
// Build: gcc -O3 -march=native -o bitcheck bitcheck.c     Usage: bitcheck file t v
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <time.h>
#include <immintrin.h>
static int t,v,k,sel[6]; static long n; static unsigned char **row; static long long nsets,nbad; static int fb[6]; static __m256i *B; static size_t Bcap;
static void lasttwo(int**part,int*len,int parts,int from){ // part[p][0..len[p]-1]: row numbers of part p
  int nc=k-from; static unsigned char*miss; if(!miss) miss=malloc((size_t)k*k); memset(miss,0,(size_t)k*k);
  for(int p=0;p<parts;p++){ int W=(len[p]+255)/256; if(!W){ memset(miss,1,(size_t)k*k); break; } size_t need=(size_t)nc*v*W; if(need>Bcap){ Bcap=need*2; if(B)_mm_free(B); B=_mm_malloc(Bcap*32,32); } memset(B,0,need*32); unsigned long long*w=(unsigned long long*)B;
    for(int i=0;i<len[p];i++){ const unsigned char*r=row[part[p][i]]; for(int c=0;c<nc;c++) w[((size_t)(c*v+r[from+c])*W*4)+(i>>6)]|=1ULL<<(i&63); }
    for(int c=0;c<nc-1;c++) for(int d=c+1;d<nc;d++){ int bad=0; for(int x=0;x<v;x++){ const __m256i*a=B+(size_t)(c*v+x)*W; const __m256i*b=B+(size_t)(d*v)*W; for(int y=0;y<v;y++,b+=W){ int z=1; for(int e=0;e<W;e++) z&=_mm256_testz_si256(a[e],b[e]); bad|=z; } } if(bad) miss[(size_t)(from+c)*k+from+d]=1; } }
  for(int c=from;c<k-1;c++) for(int d=c+1;d<k;d++){ nsets++; if(miss[(size_t)c*k+d]){ if(!nbad++){ for(int i=0;i<t-2;i++)fb[i]=sel[i]; fb[t-2]=c; fb[t-1]=d; } } } }
static void split(int depth,int from,int**part,int*len,int parts){ if(depth==t-2){ lasttwo(part,len,parts,from); return; }
  for(int c=from;c<=k-(t-depth);c++){ sel[depth]=c; int**np=malloc(sizeof(int*)*parts*v),*nl=calloc((size_t)parts*v,sizeof(int)),*buf=malloc(sizeof(int)*n),pos=0; for(int p=0;p<parts;p++) for(int i=0;i<len[p];i++) nl[p*v+row[part[p][i]][c]]++; for(int p=0;p<parts*v;p++){ np[p]=buf+pos; pos+=nl[p]; nl[p]=0; } for(int p=0;p<parts;p++) for(int i=0;i<len[p];i++){ int r=part[p][i],q=p*v+row[r][c]; np[q][nl[q]++]=r; } split(depth+1,c+1,np,nl,parts*v); free(np); free(nl); free(buf); } }
int main(int argc,char**argv){ if(argc!=4||(t=atoi(argv[2]))<3||t>6||(v=atoi(argv[3]))<2||v>64) return 2; FILE*f=fopen(argv[1],"r"); if(!f){ printf("cannot open %s\n",argv[1]); return 2; } clock_t t0=clock(); static char line[1<<16]; long cap=0; const char*nm=argv[1]; for(const char*p=argv[1];*p;p++) if(*p=='/'||*p=='\\') nm=p+1;
  while(fgets(line,sizeof line,f)){ unsigned char tmp[4096]; int c=0; char*p=line; for(;;){ while(isspace((unsigned char)*p)) p++; if(!*p) break; char*e; long x=strtol(p,&e,10); if(e==p||x<0||x>=v||c>=4096){ printf("FAIL %s: bad entry in row %ld\n",nm,n+1); return 1; } tmp[c++]=(unsigned char)x; p=e; } if(!c) continue; if(!k) k=c; if(c!=k){ printf("FAIL %s: row %ld has %d entries, expected %d\n",nm,n+1,c,k); return 1; } if(n==cap) row=realloc(row,sizeof(*row)*(cap=cap?2*cap:1024)); row[n]=malloc(k); memcpy(row[n++],tmp,k); }
  fclose(f); if(k<t){ printf("FAIL %s: only %d columns\n",nm,k); return 1; } int*all=malloc(sizeof(int)*n),len=(int)n; for(long i=0;i<n;i++) all[i]=(int)i; split(0,0,&all,&len,1); long long want=1; for(int i=0;i<t;i++) want=want*(k-i)/(i+1); int ok=nbad==0&&nsets==want;
  printf("%s %s: N=%ld k=%d v=%d t=%d, %lld of %lld column sets looked at, %lld not covered",ok?"PASS":"FAIL",nm,n,k,v,t,nsets,want,nbad); if(nbad){ printf(", first:"); for(int i=0;i<t;i++) printf(" %d",fb[i]); } printf(" [%.1f s]\n",(double)(clock()-t0)/CLOCKS_PER_SEC); return ok?0:1; }
