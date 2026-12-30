/* Round-robin SmallCrush, exact allocation and output convention of the CA. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "unif01.h"
#include "bbattery.h"
#define M 2147483647ULL
#define A 62089911ULL
#define L 6500000ULL
#define M1 4294967087LL
#define M2 4294944443LL
static uint64_t st[16],ct[16],mult,s[16][6];
static int scheme,rankno;
static const uint64_t J1[3][3]={{2427906178,3580155704,949770784},{226153695,1230515664,3580155704},{1988835001,986791581,1230515664}},J2[3][3]={{1464411153,277697599,1610723613},{32183930,1464411153,1022607788},{2824425944,32183930,2093834863}};
static void jump(uint64_t *v,const uint64_t j[3][3],uint64_t m){uint64_t w[3]={0};for(int i=0;i<3;i++)for(int k=0;k<3;k++)w[i]=(w[i]+j[i][k]*v[k]%m)%m;for(int i=0;i<3;i++)v[i]=w[i];}
static int64_t mod(int64_t x,int64_t m){int64_t r=x%m;return r<0?r+m:r;}
static uint64_t mpow(uint64_t x,uint64_t e){uint64_t r=1;while(e){if(e&1)r=r*x%M;x=x*x%M;e>>=1;}return r;}
static double draw(void){
 int i=rankno;rankno=(rankno+1)%16;
 if(++ct[i]>(scheme==0?L-1:L)){fprintf(stderr,"ALLOCATION EXCEEDED\n");exit(3);}
 if(scheme!=2){st[i]=st[i]*mult%M;return (double)st[i]/M;}
 uint64_t *v=s[i];
 int64_t p1=mod(1403580*(int64_t)v[1]-810728*(int64_t)v[0],M1),p2=mod(527612*(int64_t)v[5]-1370589*(int64_t)v[3],M2);
 v[0]=v[1];v[1]=v[2];v[2]=p1;v[3]=v[4];v[4]=v[5];v[5]=p2;
 return (double)(p1>p2?p1-p2:p1-p2+M1)*2.328306549295727688e-10;
}
int main(int argc,char **argv){
 if(argc!=4)return 2;int test=atoi(argv[3]);if(test<1||test>10)return 2;scheme=atoi(argv[1]);int k=atoi(argv[2]);if(scheme<0||scheme>2||k<0||k>=20)return 2;
 uint64_t seed=123*mpow(A,k*16ULL*L)%M;mult=scheme==0?mpow(A,16):A;
 uint64_t v[6]={12345,12345,12345,12345,12345,12345};
 for(int j=0;j<16*k;j++){jump(v,J1,M1);jump(v+3,J2,M2);}
 for(int i=0;i<16;i++){st[i]=seed*mpow(A,i*(scheme==0?1:L))%M;for(int j=0;j<6;j++)s[i][j]=v[j];jump(v,J1,M1);jump(v+3,J2,M2);}
 char name[100];snprintf(name,sizeof name,"P=16 round-robin scheme=%d replicate=%d",scheme,k);
 unif01_Gen *gen=unif01_CreateExternGen01(name,draw);int rep[11]={0};rep[test]=1;bbattery_RepeatSmallCrush(gen,rep);
 printf("RESULTS");for(int j=0;j<bbattery_NTests;j++)printf("\t%s=%.17g",bbattery_TestNames[j],bbattery_pVal[j]);puts("");
 printf("COUNTS");for(int i=0;i<16;i++)printf(" %llu",(unsigned long long)ct[i]);puts("");
 unif01_DeleteExternGen01(gen);return 0;
}
