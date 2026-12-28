// Exercise the exact representation, including the outer endpoint.
// The two states are synthetic. They are not asserted to be reachable.
#ifdef NDEBUG
#error Assertions required
#endif
#define main schedule_cli
#include SCHEDULE
#undef main
int main(){
    Filter F{}; V left{}; F.Q=30; ++F.mark;
    F.event[30][2]=1;
    assert(!F.repeated(26,left,false));
    assert(F.repeated(26,left,false));
    F.event[30][2]=0;
    F.event[30][3]=1;
    assert(!F.repeated(26,left,false));
    assert(F.repeated(26,left,false));
    ++F.event[30][3];
    assert(!F.repeated(26,left,false));
    assert(!F.repeated(26,left,true));
    assert(F.repeated(26,left,true));
    ++F.mark;
    assert(!F.repeated(26,left,true));
    cout<<SCHEDULE<<" outer endpoint and run identity retained"<<endl;
}
