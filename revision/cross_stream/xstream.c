/* Cross-stream checks for the Bioengineering revision (reviewer 2, comment 3).
   Streams as in ca/serial/rng_emul.f90 (P = 16, L = 6.5e6, replicate k):
     leap : rank r starts at a^r ybase, multiplier a^P;  block: rank r starts at a^(rL) ybase, multiplier a
     mrg  : MRG32k3a RngStreams streams kP .. kP+P-1 (package seed 12345 x 6)
   ybase = a^(kPL) y1, y1 = 123.
   usage: xstream smallcrush <arm> <k>     SmallCrush on the round-robin interleaving of the P streams
          xstream corr <arm> <k> <n>        pairwise correlations between streams at lags -2..2 (n draws per stream) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include "unif01.h"
#include "bbattery.h"
#define P 16
static const int64_t M=2147483647, A=62089911, L=6500000, Y1=123;
static const int64_t M1=4294967087LL, M2=4294944443LL, A12=1403580, A13N=810728, A21=527612, A23N=1370589;
static const int64_t J1[3][3]={{2427906178LL,3580155704LL,949770784LL},{226153695LL,1230515664LL,3580155704LL},{1988835001LL,986791581LL,1230515664LL}};
static const int64_t J2[3][3]={{1464411153LL,277697599LL,1610723613LL},{32183930LL,1464411153LL,1022607788LL},{2824425944LL,32183930LL,2093834863LL}};
static int arm; static int64_t mult, st[P], g[P][6]; static int cur=0;
static int64_t powmod(int64_t a,int64_t e){int64_t r=1;a%=M;while(e){if(e&1)r=r*a%M;a=a*a%M;e>>=1;}return r;}
static int64_t mulmod32(int64_t a,int64_t b,int64_t m){int64_t ahi=a>>16,alo=a&65535,r=(ahi*b)%m;r=(r*65536+alo*b)%m;return r;}
static void jump(int64_t s[6]){int64_t w[6];for(int i=0;i<3;i++){w[i]=0;w[i+3]=0;for(int k=0;k<3;k++){w[i]=(w[i]+mulmod32(J1[i][k],s[k],M1))%M1;w[i+3]=(w[i+3]+mulmod32(J2[i][k],s[k+3],M2))%M2;}}memcpy(s,w,sizeof w);}
static double draw(int r){
  if(arm==2){int64_t *x=g[r];int64_t p1=(A12*x[1]-A13N*x[0])%M1;if(p1<0)p1+=M1;x[0]=x[1];x[1]=x[2];x[2]=p1;
    int64_t p2=(A21*x[5]-A23N*x[3])%M2;if(p2<0)p2+=M2;x[3]=x[4];x[4]=x[5];x[5]=p2;
    return (p1>p2? (double)(p1-p2):(double)(p1-p2+M1))*2.328306549295727688e-10;}
  st[r]=mult*st[r]%M; return (double)st[r]/(double)M;}
static double interleaved(void){double u=draw(cur);cur=(cur+1)%P;return u;}
static void init(const char *a,int k){
  arm=!strcmp(a,"leap")?0:!strcmp(a,"block")?1:!strcmp(a,"mrg")?2:-1; if(arm<0){fprintf(stderr,"arm?\n");exit(1);}
  if(arm==2){int64_t s[6]={12345,12345,12345,12345,12345,12345};for(int i=0;i<k*P;i++)jump(s);for(int r=0;r<P;r++){memcpy(g[r],s,sizeof s);jump(s);}return;}
  int64_t yb=powmod(A,(int64_t)k*P*L)*Y1%M; mult=(arm==0)?powmod(A,P):A;
  for(int r=0;r<P;r++) st[r]=powmod(A,arm==0?(int64_t)r:(int64_t)r*L)*yb%M;}
int main(int argc,char**argv){
  if(argc<4){fprintf(stderr,"usage\n");return 1;}
  init(argv[2],atoi(argv[3]));
  if(!strcmp(argv[1],"smallcrush")){char nm[96];snprintf(nm,sizeof nm,"interleaved %s P=16 k=%s",argv[2],argv[3]);
    unif01_Gen*gen=unif01_CreateExternGen01(nm,interleaved);bbattery_SmallCrush(gen);
    printf("PVALS");for(int i=0;i<bbattery_NTests;i++)printf("\t%s=%.4g",bbattery_TestNames[i],bbattery_pVal[i]);printf("\n");return 0;}
  long n=atol(argv[4]); double s1[P]={0},s2[P]={0},sx[5][P][P]; memset(sx,0,sizeof sx);
  double prev[3][P]; memset(prev,0,sizeof prev);   /* prev[0] = current, prev[1] = j-1, prev[2] = j-2 */
  for(long j=0;j<n;j++){ for(int r=0;r<P;r++){prev[2][r]=prev[1][r];prev[1][r]=prev[0][r];prev[0][r]=draw(r);s1[r]+=prev[0][r];s2[r]+=prev[0][r]*prev[0][r];}
    for(int r=0;r<P;r++)for(int s=0;s<P;s++){ if(r!=s) sx[2][r][s]+=prev[0][r]*prev[0][s];
       if(j>=1) sx[1][r][s]+=prev[0][r]*prev[1][s]; if(j>=2) sx[0][r][s]+=prev[0][r]*prev[2][s]; } }
  /* lags: index 2 = lag 0 (pairs r<s), 1 = lag 1 (u_r(j) with u_s(j-1)), 0 = lag 2; negative lags are the transposes */
  double zmax=0; int nexc=0, ntest=0; double thr=3.935; /* Bonferroni: two-sided 5% over 600 tests, z_{1-0.05/1200} */ int lagmax=0,rmax=0,smax=0;
  for(int li=0;li<3;li++){int lag=2-li; for(int r=0;r<P;r++)for(int s=0;s<P;s++){ if(li==2&&s<=r)continue; if(li<2&&r==s)continue;
     long nn=n-lag; double mr=s1[r]/n, ms=s1[s]/n; double cov=sx[li][r][s]/nn-mr*ms; double vr=s2[r]/n-mr*mr, vs=s2[s]/n-ms*ms;
     double rho=cov/sqrt(vr*vs), z=rho*sqrt((double)nn); ntest++; if(fabs(z)>thr)nexc++; if(fabs(z)>zmax){zmax=fabs(z);lagmax=lag;rmax=r;smax=s;} }}
  printf("arm=%s k=%s n=%ld tests=%d max|z|=%.3f (lag %d, streams %d,%d) exceed|z|>%.3f: %d\n",argv[2],argv[3],n,ntest,zmax,lagmax,rmax,smax,thr,nexc);
  return 0;}
