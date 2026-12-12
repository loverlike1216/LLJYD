#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
struct Data {uint32_t x[8];};
int main(int argc,char**argv){
 if(argc!=4)return 1;
 unsigned op=atoi(argv[1]),rm=atoi(argv[2]),id=atoi(argv[3]);
 FILE*f=fopen("vectors.bin","rb+");if(!f)return 2;
 fseek(f,0,SEEK_END);long offset=ftell(f);
 uint32_t n=0;
 fwrite(&id,4,1,f);fwrite(&n,4,1,f);
 int args=op==3?3:(op>=8&&op<=12)?1:2;
 char s[160];Data batch[4096];int k=0;
 while(fgets(s,sizeof(s),stdin)){
  char*p=s,*q;
  Data d={};
  for(int i=0;i<args+2;i++){
   unsigned long x=strtoul(p,&q,16);if(q==p)return 3;p=q;
   d.x[i<args?i:i-args+6]=x;
  }
  d.x[3]=op+(rm<<8);
  batch[k++]=d;n++;
  if(k==4096){if(fwrite(batch,32,k,f)!=4096)return 4;k=0;}
 }
 if(k&&fwrite(batch,32,k,f)!=(unsigned)k)return 5;
 if(fseek(f,offset+4,SEEK_SET)||fwrite(&n,4,1,f)!=1||fclose(f))return 6;
 printf("%u %u\n",id,n);return !n;
}
