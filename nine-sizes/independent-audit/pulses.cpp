// Directly follow unit cross-sections. Enumerate every feasible live subset
// at each integer tick. No choice of next event or search limit is used.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Word=uint64_t;
using Row=vector<int>;
vector<Row> rows(string path){
    ifstream in(path);assert(in);
    string line;vector<Row> out;
    while(getline(in,line)){istringstream input(line);int x;Row r;while(input>>x)r.push_back(x);out.push_back(r);}
    return out;
}
struct Instance{
    int m,f,R,T,E,L;
    Row sides;
    vector<vector<int>> options;
    vector<Word> edges;
    int ends[10]{};
    map<Word,int> minima;
    void follow(int t,int used,int active,Word graph){
        int alive=active;
        for(int j=0;j<m;j++)if(ends[j]==t)alive&=~(1<<j);
        if(!alive && used==(1<<m)-1){
            auto [it,n]=minima.emplace(graph,t);
            if(!n)it->second=min(it->second,t);
            return;
        }
        if(t==L)return;
        for(int j=0;j<m;j++)if(!(used>>j&1)&&t+sides[j]>L)return;
        for(int next:options[alive]){
            if((next&used)!=alive)continue;
            int add=next^alive;
            for(int a=add;a;a&=a-1){int j=countr_zero(unsigned(a));ends[j]=t+sides[j];}
            follow(t+1,used|next,next,graph|edges[next]);
            for(int a=add;a;a&=a-1)ends[countr_zero(unsigned(a))]=0;
        }
    }
    int bound(const Row&r,bool primary){
        int c=r[1];f=r[2];R=c*f;E=r[3];
        T=primary?(c<=3?37:c<=5?35:c==6?33:32):30;
        sides=Row(r.begin()+4,r.end());m=sides.size();assert(m>=4&&m<=10);
        int energy=0;for(auto a:sides)energy+=10000*R/a;assert(E==energy);
        L=10000*R*T/E;
        edges.resize(1<<m);options.resize(1<<m);
        for(int v=1;v<(1<<m);++v){
            int sum=0,b=0;
            for(int i=0;i<m;i++){
                if(v>>i&1)sum+=sides[i];
                for(int j=i+1;j<m;j++,b++)if((v>>j&1)&&(v>>i&1))edges[v]|=Word(1)<<b;
            }
            if(sum>R||sum%f)continue;
            int w=v;
            for(;;){options[w].push_back(v);if(!w)break;w=(w-1)&v;}
        }
        follow(0,0,0,0);
        int duration=L+1;
        for(auto [g,x]:minima)if(x<duration)for(auto [h,y]:minima)
            if(!(g&h))duration=min(duration,max(x,y));
        if(duration>L)return 0;
        return max(E,10000*int((1LL*E*duration+10000*R-1)/(10000*R)));
    }
};
int main(int argc,char**argv){
    assert(argc==3);string ref=string(argv[1])+"/",prior=string(argv[2])+"/";
    for(auto [src,out]:vector<pair<string,string>>{{"choices","exact"},{"rare","rv2"},{"short8","best8"},{"nineL","p9L"}}){
        auto candidates=rows((src=="choices"?prior:ref)+src+".txt");
        vector<Row> good;
        for(auto r:candidates){
            Instance I{};
            int val=I.bound(r,src=="choices");
            if(val){r[3]=val;good.push_back(r);}
        }
        assert(good==rows(ref+out+".txt"));
        cout<<src<<" "<<candidates.size()<<" retained "<<good.size()<<" exact rows and energies agree"<<endl;
    }
}
