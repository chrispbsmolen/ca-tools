// One starter under Z_m (columns) x Z_3 (symbols), optional fixed column (value e in the starter row), optional 3 constant rows.
// Rows: for c in Z_3, shift i: (s[(j+i)%m]+c for j<m ; e+c if fixed column). N = 3m (+3 with constant rows). k = m (+1).
// usage: starter3g m fixed(0/1) const(0/1) [maxprint]
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  int m=atoi(argv[1]), fx=atoi(argv[2]), cn=atoi(argv[3]); long maxprint=argc>4?atol(argv[4]):3;
  long total=1; for(int i=0;i<m-1;i++) total*=3;
  int s[64]; long found=0; int full=511, base=cn?1:0;
  for(long x=0;x<total;x++){
    long y=x; s[0]=0; for(int i=1;i<m;i++){ s[i]=y%3; y/=3; }
    int ok=1;
    for(int a=1;a<m&&ok;a++) for(int b=a+1;b<m&&ok;b++){
      int mask=base;
      for(int i=0;i<m;i++){ int d1=(s[(i+a)%m]-s[i]+3)%3, d2=(s[(i+b)%m]-s[i]+3)%3; mask|=1<<(d1*3+d2); }
      if(mask!=full) ok=0;
    }
    if(!ok) continue;
    if(!fx){ found++; if(found<=maxprint){ for(int i=0;i<m;i++) printf("%d",s[i]); printf("\n"); } continue; }
    for(int e=0;e<3;e++){
      int ok2=1;
      for(int a=1;a<m&&ok2;a++){ int mask=base;
        for(int i=0;i<m;i++){ int d1=(s[(i+a)%m]-s[i]+3)%3, d2=(e-s[i]+3)%3; mask|=1<<(d1*3+d2); }
        if(mask!=full) ok2=0; }
      if(ok2){ found++; if(found<=maxprint){ for(int i=0;i<m;i++) printf("%d",s[i]); printf(" e=%d\n",e); } }
    }
  }
  printf("m=%d fixed=%d const=%d N=%d k=%d: %ld starters (s0=0)\n",m,fx,cn,3*m+3*cn,m+fx,found);
  return 0;
}
