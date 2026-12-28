// A second schedule search. By default no memoization at either level.
// -DREUSE enables exact keys for the large-batch option.
// Compile as C++20. Both local and global limits are conservative.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Counts=array<int,24>;
using Wide=__uint128_t;
struct Rule { Counts allocated{},goal{}; vector<Counts> pinned; };
int Q,N,F,scale,rankCount,area[24],lengths[24];
int boardBudget,stepBudget;
long long visits,planes,boardStops,stops,tries;
string folder;
Counts total;
vector<Rule> templates;
bool constantAxis[24];
void load(int family){
    string file=folder+"/rule"+to_string(family)+".txt";
    ifstream in(file);assert(in);int r,n;Counts indices{};
    assert(in>>scale>>r);assert(Q%scale==0 && r<=rankCount);
    fill_n(constantAxis,24,false);
    for(int j=0;j<r;j++){
        int s;assert(in>>s);int i=find(lengths,lengths+rankCount,(Q/scale)*s)-lengths;
        assert(i<rankCount);indices[j]=i;constantAxis[i]=true;
    }
    auto row=[&](Counts &v){for(int j=0;j<r;j++)assert(in>>v[indices[j]]);};
    assert(in>>n);templates.clear();templates.resize(n);
    for(auto&t:templates){
        row(t.allocated);row(t.goal);t.pinned.resize(scale);
        for(auto &line:t.pinned)row(line);
        for(int i=0;i<rankCount;i++){
            int h=0;for(auto&z:t.pinned)h+=z[i]*(Q/scale);
            assert(h==lengths[i]*t.allocated[i]);
        }
    }
    int e;assert(!(in>>e));
}
// At every point of a free side, perpendicular lines cross disjoint sets
// of neighbours. First find coordinatewise minima among all possible lines.
bool lines(const Counts &v,int width,int dim,const Counts*fixed){
    Counts ids{},row{},hi{}; int m=0;
    int mins[24][24];uint64_t mask[24]{};
    int until[25]{};
    for(int i=0;i<rankCount;i++)if(v[i])ids[m++]=i;
    for(int i=m;i--;){
        fill_n(mins[i],m,48);
        until[i]=until[i+1]+lengths[ids[i]]*v[ids[i]];
    }
    auto dfs=[&](auto&&self,int j,int left,bool hit)->void{
        if(left>until[j])return;
        if(j==m){
            if(!hit)return;
            for(int i=0;i<m;i++){
                mask[i]|=uint64_t(1)<<row[i];
                hi[i]=max(hi[i],row[i]);
                if(row[i])for(int k=0;k<m;k++)mins[i][k]=min(mins[i][k],row[k]);
            }
            return;
        }
        int i=ids[j],s=lengths[i],a=max(0,(left-until[j+1]+s-1)/s);
        for(int c=min(v[i],left/s);c>=a;--c){
            row[j]=c;
            self(self,j+1,left-s*c,hit||(c&&(fixed?(*fixed)[i]>0:constantAxis[i])));
        }
    };
    dfs(dfs,0,width,false);
    for(int j=0;j<m;j++){
        int i=ids[j],s=lengths[i],cnt=v[i];
        if(!hi[j])return false;
        auto measure=[&](int z){return dim==3?z*z:z;};
        if(cnt*measure(s)>hi[j]*measure(width))return false;
        for(int l=0;l<m;l++)if(mins[j][l]){
            int a=ids[l];
            if(dim*measure(s)*(mins[j][l]-(l==j))>measure(min(s,lengths[a]))*(v[a]-(l==j)))return false;
        }
        if(dim==2){
            uint64_t DP=1;
            for(int b=1;b*s<width+s;b++){
                uint64_t next=0;
                for(uint64_t t=mask[j];t;t&=t-1)next|=DP<<countr_zero(t);
                if((b+1)*s>width&&!(next>>cnt&1))return false;
                if(next==DP){if(!(DP>>cnt&1))return false;break;}
                DP=next;
            }
        }
    }
    return true;
}
#ifdef REUSE
unordered_map<string,bool> boardCache;
#endif
struct Board{
    Counts left;int height[121]{},fuel;
    bool place(int pending){
        if(!pending)return true;
        if(--fuel<0){boardStops++;return true;}
        Wide cover=1;
        for(int i=0;i<rankCount;i++)for(int u=0;u<left[i];u++)cover|=cover<<lengths[i];
        int a=-1,w=Q+1,z=0;
        for(int j=0,k;j<Q;j=k){
            int h=height[j];k=j+1;
            while(k<Q && height[k]==h)k++;
            if(h==Q)continue;
            if(!(cover>>(Q-h)&1))return false;
            if((!j||height[j-1]>h)&&(k==Q||height[k]>h)){
                if(!(cover>>(k-j)&1))return false;
                if(k-j<w)w=k-j,a=k,z=h;
            }
        }
        assert(a>=0);
        for(int i=0;i<rankCount;i++)if(left[i]){
            int s=lengths[i];if(s>w||z+s>Q)continue;
            --left[i];fill(height+a-s,height+a,z+s);
            if(place(pending-1))return true;
            fill(height+a-s,height+a,z);++left[i];
        }
        return false;
    }
    bool accepts(Counts v,const Counts &pins){
        ++planes;int leftCount=0,check=0;
        for(int i=0;i<rankCount;i++){v[i]+=pins[i];leftCount+=v[i];check+=area[i]*v[i];}
        assert(check==Q*Q);
#ifdef REUSE
        string key;key.reserve(3*leftCount+1);key.push_back(char(Q));
        for(int i=0;i<rankCount;i++)if(v[i]){
            key.push_back(char(lengths[i]));key.push_back(char(v[i]));key.push_back(char(pins[i]));
        }
        auto known=boardCache.find(key);if(known!=boardCache.end())return known->second;
        if(boardCache.size()>800000)boardCache.clear();
#endif
        bool ok=false;
        if(lines(v,Q,2,&pins)){left=v;fuel=boardBudget;ok=place(leftCount);}
#ifdef REUSE
        boardCache.emplace(move(key),ok);
#endif
        return ok;
    }
};
struct Attempt{
    Counts reserve{},centre{},layers[121]{},pin[121]{};
    int remaining[121]{},last,limit;
    bool cut=false;
#ifdef REUSE
    unordered_set<string> history;
#endif
    bool run(int t,bool hit){
        if(t==Q)return hit&&reserve==Counts{};
        if(!hit&&t>=last)return false;
        if(--limit<0){cut=true;return true;}
        ++visits;
        int need=remaining[t],nextStop=t+1,stock[25]{},factor[25]{};
        for(int i=rankCount;i--;){
            if(!hit&&layers[t][i]+reserve[i]<centre[i])return false;
            if(reserve[i]&&t+lengths[i]>Q)return false;
            stock[i]=stock[i+1]+reserve[i]*area[i];
            factor[i]=reserve[i]?gcd(factor[i+1],area[i]):factor[i+1];
        }
#ifdef REUSE
        // Complete future coverage for this trial, by duration of each run
        // of equal stock. All counts are nonnegative and at most 47.
        string key;
        key.push_back(char(t));key.push_back(char(hit));
        for(int i=0;i<rankCount;i++){
            key.push_back(char(reserve[i]));key.push_back(char(layers[t][i]));
            for(int j=t;j<Q&&layers[j][i];j++){
                int next=(j+1==Q?0:layers[j+1][i]);
                key.append(layers[j][i]-next,char(j+1));
            }
        }
        if(!history.insert(move(key)).second)return false;
#endif
        // In the open slab to the next change no positive area can start.
        while(nextStop<Q&&pin[nextStop]==pin[t]&&layers[nextStop]==layers[t])nextStop++;
        auto span=[&](auto&&self,int i,int a,int next)->bool{
            if(!a){
                bool mid=hit||layers[t]==centre;
                if(!mid&&next>=last)return false;
                Board b{};
                if(!b.accepts(layers[t],pin[t]))return false;
                return run(next,mid);
            }
            if(a>stock[i]||!factor[i]||a%factor[i])return false;
            int end=t+lengths[i],unit=area[i];
            int least=max(0,(a-stock[i+1]+unit-1)/unit);
            for(int k=min(reserve[i],a/unit);k>=least;--k){
                if(k){
                    reserve[i]-=k;
                    for(int u=t;u<end;u++){
                        layers[u][i]+=k;remaining[u]-=unit*k;
                    }
                }
                bool allowed=self(self,i+1,a-unit*k,k?min(next,end):next);
                if(k){
                    reserve[i]+=k;
                    for(int u=t;u<end;u++){
                        layers[u][i]-=k;remaining[u]+=unit*k;
                    }
                }
                if(allowed)return true;
            }
            return false;
        };
        return need>=0&&span(span,0,need,nextStop);
    }
    bool check(const Rule&r,bool reflect){
        int weight=0;centre=r.goal;last=0;
        for(int i=0;i<rankCount;i++){
            reserve[i]=total[i]-r.allocated[i];
            if(reserve[i]<centre[i])return false;
            weight+=centre[i]*area[i];
        }
        for(int t=0;t<Q;t++){
            pin[t]=r.pinned[(reflect?Q-1-t:t)/(Q/scale)];
            int a=Q*Q;
            for(int i=0;i<rankCount;i++)a-=pin[t][i]*area[i];
            remaining[t]=a;
            if(2*t<Q&&weight==a)last=t+1;
        }
        if(!last)return false;
        ++tries;limit=stepBudget;
        bool potential=run(0,false);stops+=cut;
        return potential;
    }
};
bool accepts(){
    if(!lines(total,Q,3,nullptr))return false;
    for(auto&r:templates)for(bool reverse:{false,true}){
        Attempt a{};
        if(a.check(r,reverse))return true;
    }
    return false;
}
int main(int argc,char**argv){
    assert(argc==4);folder=argv[1];stepBudget=stoi(argv[2]);boardBudget=stoi(argv[3]);
    string line;int tested=0,survive=0;
    while(getline(cin,line)){
        istringstream f(line);assert(f>>N>>Q>>F);
        assert(Q<=120&&N<=47);rankCount=0;total={};int x,n,volume=0,sum=0;
        while(f>>x>>n){
            assert(rankCount<24&&x>0&&x<Q&&n>0);
            lengths[rankCount]=x;area[rankCount]=x*x;total[rankCount++]=n;
            volume+=x*x*x*n;sum+=n;
        }
        assert(volume==Q*Q*Q&&sum==N);load(F);
        if(accepts()){cout<<line<<'\n';survive++;}
        if(++tested%10000==0)cerr<<tested<<" forwarded "<<survive<<" visits "<<visits<<" local "<<boardStops<<" global "<<stops<<endl;
    }
    cerr<<"tested "<<tested<<" retained "<<survive<<" trials "<<tries<<" visits "<<visits<<" planes "<<planes<<" inner limits "<<boardStops<<" schedule limits "<<stops<<endl;
}
