// Exact identity of memo states. Include the final tick, labels and copies.
#define main omitted
#include "qs9.cpp"
#undef main
int main(){
   V left{};
   Filter p{};p.mark=1;p.Q=24;
   assert(!p.repeated(1,left,false));
   p.event[24][2]=1;assert(!p.repeated(1,left,false));
   p.event[24][2]=2;assert(!p.repeated(1,left,false));
   p.event[24][2]=1;p.event[24][3]=1;
   assert(!p.repeated(1,left,false));
   assert(p.repeated(1,left,false));
   assert(!p.repeated(1,left,true));
   cout<<"End point, multiplicity, label, exact repeat and central flag passed.\n";
}
