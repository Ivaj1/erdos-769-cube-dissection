#define main generator_main
#include "plus.cpp"
#undef main
int main(){
 warm();
 init();pool.erase(remove_if(pool.begin(),pool.end(),[](Rec&r){return r.f!=2||r.m!=8;}),pool.end());
 assert(pool.size()==1);
 for(int c=1;c<=15;c++){
   Gen g;g.run((c<=12?30:29),c,10);
   for(auto p:g.possibilities){
      cout<<0<<" "<<c<<" "<<p.f<<" "<<p.score;
      for(int k=0;k<p.m;k++)cout<<" "<<p.a[k];cout<<"\n";
   }
   cerr<<c<<" "<<g.possibilities.size()<<"\n";
 }
}
