#include "Vbench.h"
#include "verilated_vcd_c.h"
#include <array>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <cstdint>
#include <algorithm>
using namespace std;
struct Packet{uint32_t x[6]; uint64_t expected;};
struct Pending{uint64_t t,gold;};
int main(int argc,char**argv){
 if((argc!=6&&argc!=7)||sizeof(Packet)!=32) return 11;
 Verilated::commandArgs(argc,argv);
 Verilated::traceEverOn(true);
 Vbench b;
 VerilatedVcdC wave; b.trace(&wave,12);
 bool neg=atoi(argv[1]),stress=atoi(argv[2]);
 mt19937 rng(atoi(argv[3]));
 unsigned half=atoi(argv[4]), phalf=atoi(argv[5]);
 if(!neg&&!stress) wave.open("sample.vcd");
 uint64_t ticks=0, cycles=0;
 auto tick=[&](){
  for(unsigned t=0;t<2*half;t++){
   b.clk=t<half; b.pclk=((ticks/phalf)&1u); b.eval();
   if(wave.isOpen()){wave.dump(ticks); if(ticks>=3000)wave.close();}
   ticks++; Verilated::timeInc(1);
  } cycles++;
 };
 b.rst=1;b.iv=b.ordy=b.kill=0;for(int i=0;i<16;i++)tick();
 b.rst=0;
 for(int i=0;i<5;i++)tick();
 if(argc==7){
  int id=atoi(argv[6]);
  if(id==2||id==3||id==4||id==7){
   for(unsigned t=0;t<12;t++){
    b.d[0]=0x3fd5abcd;b.d[1]=0x3f734001;b.d[2]=0x3f800000;
    b.d[3]=id==2?4:id==4?0x1c000:(t%3==0?3:7+(t&1));
    b.iv=1;b.ordy=0;b.eval();if(!b.ir)return 21;tick();
    b.iv=0;for(unsigned k=0;k<t;k++)tick();
    b.kill=1;tick();b.kill=0;b.ordy=1;
    for(int k=0;k<40;k++){b.eval();if(b.ov)return 22;tick();}
   }
   cout<<"CANCEL_MATCH 12"<<endl;
  }
 }
 ifstream f("vectors.bin",ios::binary); if(!f)return 12;
 uint64_t total=0;
 ofstream events("transactions.csv");
 events<<"g,i,issue,retire,y,diag\n";
 for(;;){
  uint32_t head[2];
  f.read((char*)head,8); if(f.eof()&&!f.gcount())break;
  if(!f||!head[1])return 13;
  deque<Pending> q;
  map<unsigned,unsigned> lat;
  uint64_t start=cycles, stall=0,ctr[8]={},maxq=0,accepted=0;
  unsigned sent=0,got=0,idle=0,hold=0; Packet p{};
  bool loaded=false;
  while(got<head[1]){
   if(!loaded&&sent<head[1]){
    if(!f.read((char*)&p,sizeof p))return 14;
    copy(p.x,p.x+6,&b.d[0]); loaded=true;
   }
   // Group 30 uses serialized dependent FP operations. Integers remain independent.
   bool chain=argc==7&&atoi(argv[6])==7&&head[0]==30;
   b.iv=loaded&&!(chain&&sent%16<6&&!q.empty());
   if(stress&&!hold&&rng()%53==0)hold=1+rng()%31;
   b.ordy=hold==0;if(hold)hold--;
   b.eval();
   bool send=b.iv&&b.ir, recv=b.ov&&b.ordy;
   if(send){q.push_back({cycles,p.expected});sent++;loaded=false;accepted=cycles;}
   if(b.iv&&!b.ir)stall++;
   if(recv){
    if(q.empty())return 15;
    auto front=q.front();q.pop_front();
    uint64_t observed=b.y^(uint64_t(neg&&got==0));
    if(observed!=front.gold){
     cerr<<"MISMATCH group="<<head[0]<<" index="<<got<<" cycle="<<cycles<<hex
         <<" expected="<<front.gold<<" got="<<observed<<" diag="<<b.diag<<endl;
     return 3;
    }
    for(int j=0;j<8;j++)ctr[j]+=(b.diag>>j)&1;
    if(got<64)events<<head[0]<<","<<got<<","<<front.t<<","<<cycles<<","<<observed<<","<<b.diag<<"\n";
    lat[cycles-front.t]++;got++;idle=0;
   }
   maxq=max<uint64_t>(maxq,q.size());
   if(++idle>4096){cerr<<"WATCHDOG "<<sent<<" "<<got<<endl;return 4;}
   tick();
   if(Verilated::gotFinish())return 17;
  }
  total+=got;
  cout<<head[0]<<" n="<<got<<" cycles="<<cycles-start<<" last_accept="<<accepted-start
      <<" blocked="<<stall<<" maxq="<<maxq<<" events=";
  for(auto c:ctr)cout<<c<<",";
  cout<<" latency=";for(auto [k,v]:lat)cout<<k<<":"<<v<<",";
  cout<<endl;
 }
 b.iv=0;b.ordy=1;
 for(int i=0;i<16;i++){b.eval();if(b.ov)return 18;tick();}
 if(wave.isOpen())wave.close();b.final();
 if(!total||neg)return 19;
 cout<<"RTL_MATCH "<<total<<endl;
}
