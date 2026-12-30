#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define M 2147483647ULL
#define A 62089911ULL
#define L 6500000ULL
static uint64_t mpow(uint64_t x,uint64_t e){uint64_t r=1;while(e){if(e&1)r=r*x%M;x=x*x%M;e>>=1;}return r;}
int main(int argc,char**argv){
 if(argc!=4)return 2;
 int block=atoi(argv[1]),k=atoi(argv[2]); size_t n=strtoull(argv[3],0,10); 
 uint64_t seed=123*mpow(A,k*16ULL*L)%M,b=block?A:mpow(A,16);
 uint32_t *v=malloc(n*sizeof(*v)); if(!v)return 3;
 for(int i=0;i<16;i++){uint64_t y=seed*mpow(A,i*(block?L:1))%M;for(size_t j=0;j<n;j++){y=y*b%M;v[j]=(uint32_t)y;}if(fwrite(v,sizeof(*v),n,stdout)!=n)return 4;}
 free(v);return 0;
}
