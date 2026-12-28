#define main layers_driver
#include "layer.cpp"
#undef main
int main(){
 Filter f{}; f.mark=1;f.Q=120;V v{};
 f.event[120][1]=1;
 assert(!f.repeated(32,v,0));
 assert(f.repeated(32,v,0));
 f.event[120][1]=0;
 assert(!f.repeated(32,v,0));
 f.event[120][2]=1;
 assert(!f.repeated(32,v,0));
 f.event[120][2]=2;
 assert(!f.repeated(32,v,0));
 assert(!f.repeated(32,v,1));
 assert(f.repeated(32,v,1));
 v[23]=7;assert(!f.repeated(32,v,1));
 f.event[120][2]=47;assert(!f.repeated(32,v,1));
 assert(f.repeated(32,v,1));
 cout<<"right endpoint, label, count, central flag and 72-word key OK\n";
}