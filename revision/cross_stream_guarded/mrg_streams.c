#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define M1 4294967087LL
#define M2 4294944443LL
static const uint64_t J1[3][3]={{2427906178,3580155704,949770784},{226153695,1230515664,3580155704},{1988835001,986791581,1230515664}},J2[3][3]={{1464411153,277697599,1610723613},{32183930,1464411153,1022607788},{2824425944,32183930,2093834863}};
static void jump(uint64_t *s,const uint64_t j[3][3],uint64_t m){uint64_t w[3]={0};for(int i=0;i<3;i++)for(int k=0;k<3;k++)w[i]=(w[i]+j[i][k]*s[k]%m)%m;for(int i=0;i<3;i++)s[i]=w[i];}
static int64_t mod(int64_t x,int64_t m){int64_t r=x%m;return r<0?r+m:r;}
int main(int argc,char**argv){
 if(argc!=3)return 2; int k=atoi(argv[1]);size_t n=strtoull(argv[2],0,10);
 uint64_t seed[6]={12345,12345,12345,12345,12345,12345}; uint32_t *v=malloc(n*sizeof(*v));if(!v)return 3;
 for(int i=0;i<k*16;i++){jump(seed,J1,M1);jump(seed+3,J2,M2);}
 for(int i=0;i<16;i++){int64_t s[6];for(int z=0;z<6;z++)s[z]=seed[z];
 for(size_t j=0;j<n;j++){int64_t p1=mod(1403580*s[1]-810728*s[0],M1),p2=mod(527612*s[5]-1370589*s[3],M2);
 s[0]=s[1];s[1]=s[2];s[2]=p1;s[3]=s[4];s[4]=s[5];s[5]=p2;v[j]=p1>p2?p1-p2:p1-p2+M1;}
 if(fwrite(v,sizeof(*v),n,stdout)!=n)return 4;
 jump(seed,J1,M1);jump(seed+3,J2,M2);}
 free(v);return 0;
}
