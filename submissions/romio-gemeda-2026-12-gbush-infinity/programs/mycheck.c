// Independent exhaustive CPHF checker for GF(8) (characteristic 2, Conway polynomial x^3 + x + 1), t = 5.
// Written separately from ca-tools' cphfcheck.c: own field tables, own elimination, own enumeration.
// For every 4-column prefix and every row it computes a nonzero normal w of the span of the 4 vectors
// (if they are independent), then the 5-set with last column c is covered in that row iff w . v[c] != 0.
// Counts: all 5-sets (must equal C(k,5)), uncovered 5-sets, and 5-sets covered only by the last row
// (with -last), printing the first few uncovered sets.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifdef _OPENMP
#include <omp.h>
#endif
#define T 5
#define Q 8
static int n, k;
static uint8_t *V;            // V[(r*k+c)*T + j]
static uint8_t M8[Q][Q], I8[Q];
static void field(void){
    // a*b in GF(2)[x]/(x^3+x+1), elements coded by bits (bit i = coefficient of x^i)
    for(int a=0;a<Q;a++) for(int b=0;b<Q;b++){
        int r=0; for(int i=0;i<3;i++) if(b>>i&1) r^=a<<i;
        for(int d=4; d>=3; d--) if(r>>d&1) r^= (0xB)<<(d-3);   // 0xB = x^3+x+1
        M8[a][b]=(uint8_t)r; }
    for(int a=1;a<Q;a++) for(int b=1;b<Q;b++) if(M8[a][b]==1) I8[a]=b;
}
static int readfam(const char *fn){
    FILE *f=fopen(fn,"r"); if(!f) return 0;
    char *line=NULL; size_t cap=0; int rows=0, cols=-1; long *buf=NULL; size_t nb=0, capb=0;
    while(getline(&line,&cap,f)>0){
        if(line[0]=='#'||line[0]=='\n') continue;
        int c=0; char *s=line, *e;
        while(1){ long x=strtol(s,&e,10); if(e==s) break; if(nb==capb){capb=capb?2*capb:1<<16; buf=realloc(buf,capb*sizeof(long));} buf[nb++]=x; c++; s=e; }
        if(cols<0) cols=c; else if(c!=cols){ fprintf(stderr,"ragged rows\n"); return 0; }
        rows++;
    }
    n=rows; k=cols; V=malloc((size_t)n*k*T);
    for(int r=0;r<n;r++) for(int c=0;c<k;c++){ long x=buf[(size_t)r*k+c];
        if(x<0||x>=32768){ fprintf(stderr,"entry out of range\n"); return 0; }
        for(int j=T-1;j>=0;j--){ V[((size_t)r*k+c)*T+j]=(uint8_t)(x%Q); x/=Q; } }   // most significant first
    free(buf); free(line); fclose(f); return 1;
}
// normal of the span of 4 vectors a[0..3] (each T entries); returns 0 if they are dependent
static int normal4(const uint8_t a[4][T], uint8_t w[T]){
    uint8_t A[4][T]; memcpy(A,a,sizeof A); int piv[4], used[T]={0};
    for(int i=0;i<4;i++){
        int pc=-1; for(int j=0;j<T;j++) if(A[i][j]){ pc=j; break; }
        if(pc<0) return 0;
        uint8_t iv=I8[A[i][pc]]; for(int j=0;j<T;j++) A[i][j]=M8[iv][A[i][j]];
        for(int r=0;r<4;r++) if(r!=i && A[r][pc]){ uint8_t f=A[r][pc]; for(int j=0;j<T;j++) A[r][j]^=M8[f][A[i][j]]; }
        piv[i]=pc; used[pc]=1;
    }
    int fr=-1; for(int j=0;j<T;j++) if(!used[j]) fr=j;
    memset(w,0,T); w[fr]=1; for(int i=0;i<4;i++) w[piv[i]]=A[i][fr];   // char 2: -x = x
    return 1;
}
int main(int argc,char**argv){
    if(argc<2){ fprintf(stderr,"usage: mycheck FAMILY [-last]\n"); return 2; }
    int last = argc>2 && !strcmp(argv[2],"-last");
    field(); if(!readfam(argv[1])) return 2;
    fprintf(stderr,"family: %d rows, %d columns\n",n,k);
    unsigned long long tot=0, unc=0, onlylast=0;
    int shown=0;
    #pragma omp parallel for schedule(dynamic,1) reduction(+:tot,unc,onlylast)
    for(int c0=0;c0<k;c0++){
        uint8_t W[64][T]; int ok[64]; uint8_t a[4][T];
        for(int c1=c0+1;c1<k;c1++) for(int c2=c1+1;c2<k;c2++) for(int c3=c2+1;c3<k;c3++){
            for(int r=0;r<n;r++){
                memcpy(a[0],V+((size_t)r*k+c0)*T,T); memcpy(a[1],V+((size_t)r*k+c1)*T,T);
                memcpy(a[2],V+((size_t)r*k+c2)*T,T); memcpy(a[3],V+((size_t)r*k+c3)*T,T);
                ok[r]=normal4(a,W[r]);
            }
            for(int c4=c3+1;c4<k;c4++){
                tot++;
                int cov=0;
                for(int r=0;r<n-(last?1:0) && !cov;r++) if(ok[r]){ const uint8_t *v=V+((size_t)r*k+c4)*T; uint8_t s=0; for(int j=0;j<T;j++) s^=M8[W[r][j]][v[j]]; if(s) cov=1; }
                if(!cov && last){ int r=n-1; if(ok[r]){ const uint8_t *v=V+((size_t)r*k+c4)*T; uint8_t s=0; for(int j=0;j<T;j++) s^=M8[W[r][j]][v[j]]; if(s){ cov=1; onlylast++; } } }
                if(!cov){ unc++;
                    #pragma omp critical
                    { if(shown<5){ fprintf(stderr,"uncovered: %d %d %d %d %d\n",c0,c1,c2,c3,c4); shown++; } } }
            }
        }
    }
    unsigned long long bin=1; for(int i=0;i<5;i++) bin=bin*(k-i)/(i+1);
    printf("columns %d rows %d: 5-sets checked %llu (C(k,5) = %llu, %s), uncovered %llu",n==0?0:k,n,tot,bin,tot==bin?"match":"MISMATCH",unc);
    if(last) printf(", covered only by the last row %llu",onlylast);
    printf("\n");
    return unc?1:(tot==bin?0:4);
}
