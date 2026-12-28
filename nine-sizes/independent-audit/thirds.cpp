// Six active squares, denominator three. Place intervals by endpoint ranks.
// This version searches both axes separately before taking their product.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
struct Axis {
    array<int,6> start{},stop{},live{};
    int graph=0;
};
vector<Axis> choices;
array<int,6> signum;
void intervals(int i,Axis &x){
    if(i<6){
        for(int a=0;a<5;a++)for(int b=a+1;b<=5;b++){
            x.start[i]=a;x.stop[i]=b;intervals(i+1,x);
        }
        return;
    }
    // Use all the ranks from zero to the final end. At least two endpoints
    // share each rank because an isolated change has nonzero residue.
    int freq[6]={},delta[6]={},event[6]={};
    for(int j=0;j<6;j++){
        int a=x.start[j],b=x.stop[j];freq[a]++;freq[b]++;
        delta[a]+=signum[j];delta[b]-=signum[j];
        event[a]^=1<<j;event[b]^=1<<j;
    }
    bool gap=false;
    for(int t=0;t<6;t++){
        if(freq[t]==0)gap=true;
        if((gap&&freq[t])||freq[t]==1||delta[t]%3)return;
        x.live[t]=event[t]^(t?x.live[t-1]:0);
    }
    x.graph=0;
    for(int k=0;k<6;k++)for(int j=0;j<k;j++)
        if(max(x.start[k],x.start[j])<min(x.stop[k],x.stop[j]))
            x.graph|=1<<(k*(k-1)/2+j);
    choices.push_back(x);
}
bool fit(const Axis &x,const Axis&y){
    int position[6];fill_n(position,6,-1);
    auto agree=[&](int k,int v){
        if(position[k]!=-1)return position[k]==v;
        position[k]=v;return true;
    };
    for(int mask:y.live)if(mask){
        int z=0;
        for(int t=0;t<6;t++)for(int i=0;i<6;i++)if((mask>>i&1)&&x.start[i]==t){
            if(!agree(t,z))return false;
            z=(z+signum[i])%3;
            if(!agree(x.stop[i],z))return false;
        }
    }
    return true;
}
int main(){
    for(int a=0;a<=6;a++){
        for(int i=0;i<6;i++)signum[i]=i<a?1:2;
        Axis z;choices.clear();intervals(0,z);
        int first=0,hits=0;
        for(auto&x:choices){
            bool ordered=true;
            for(int i=1;i<6;++i)if(signum[i]==signum[i-1] &&
                tie(x.start[i],x.stop[i])<tie(x.start[i-1],x.stop[i-1]))ordered=false;
            if(!ordered)continue;
            first++;
            for(auto&y:choices)if(!(x.graph&y.graph) && fit(x,y) && fit(y,x)){
                cout<<a;
                for(int m:x.live)cout<<' '<<m;
                for(int m:y.live)cout<<' '<<m;
                cout<<'\n';hits++;
            }
        }
        cerr<<a<<" ones "<<choices.size()<<" axes "<<first<<" canonical "<<hits<<" pairs\n";
    }
}
