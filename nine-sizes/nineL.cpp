#define main generator_main
#include "plus.cpp"
#undef main
int main(){
 warm();
 init();pool.erase(remove_if(pool.begin(),pool.end(),[](Rec&r){return r.f<3||r.f>5||r.m!=9;}),pool.end());
 assert(pool.size()==63);
 for(int c=1;c<=12;c++){
   Gen g;g.run((c<=12?30:29),c,10);
   for(auto p:g.possibilities){
      cout<<0<<" "<<c<<" "<<p.f<<" "<<p.score;
      for(int k=0;k<p.m;k++)cout<<" "<<p.a[k];cout<<"\n";
   }
   cerr<<c<<" "<<g.possibilities.size()<<"\n";
 }
}
