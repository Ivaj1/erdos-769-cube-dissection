#include "seedlib.inc"
// Positive profile checks on the seed generator. Two tilings of the two
// unoccupied half boxes after retaining six halves are supplied explicitly.
int main(){
 Q0=4;A.base={4,2,1};
 small=readSpecs("exact.txt");T8=readSpecs("best8.txt");
 for(int k:{2,3}){
    Q=4*k;HMAX=2*k;
    fill_n(stock,1200,0);fill_n(initlabel,600,false);keep.clear();
    initlabel[k]=initlabel[2*k]=true;
    stock[2*k]=6;stock[k]=4;
    int count=k==2?29:41;
    seed(4,count-10,2,12*cube(Z(k)));
    Key good{};good[0]=1;good[1]=k==2?4:5;
    if(k==3){good[2]=2;good[3]=1;}
    assert(keep.count(good));
    good[0]=k;assert(!keep.count(good));
    cout<<"Q "<<Q<<" K "<<count<<" expected witness kept, old label rejected\n";
 }
}
