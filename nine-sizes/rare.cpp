#define main generator_main
#include "plus.cpp"
#undef main
int main(){
 warm();ifstream in("thirty.txt");assert(in);
 int flag,steps;
 Rec x{};
 while(in>>x.m>>x.f>>flag>>steps){
    for(int i=0;i<x.m;i++)in>>x.r[i];
    pool.push_back(x);
 }
 for(int c=1;c<=12;c++){
   Gen g;g.run(30,c,10);
   for(auto p:g.possibilities){
      cout<<0<<" "<<c<<" "<<p.f<<" "<<p.score;
      for(int k=0;k<p.m;k++)cout<<" "<<p.a[k];cout<<"\n";
   }
   cerr<<c<<" "<<g.possibilities.size()<<"\n";
 }
}
