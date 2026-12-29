// Enumerate endpoint multigraphs by their upper-triangular multiplicities.
// Ivaj, with OpenAI Codex assistance. No imports from the original sieve.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error assertions required
#endif
constexpr int M=10;
using Vec=array<int,M>;
using Pair=pair<int,int>;
using Edges=array<Pair,M>;
struct DSU {
    Vec parent{};
    DSU(){ iota(parent.begin(),parent.end(),0); }
    int find(int i){while(parent[i]!=i)i=parent[i];return i;}
    bool add(Pair e){
        int i=find(e.first),j=find(e.second);
        if(i==j)return false;
        parent[i]=j;
        return true;
    }
};
struct Generator {
    int n=0,v=0;
    Vec incoming{};
    Edges raw{},edge{};
    long long all=0,wide=0,consistent=0,kernels=0,covers=0,passed=0;
    // Fill the entire row of starts at i, not a list of ending choices.
    void assign(int i,int used,int crossed) {
        if(i==v-1){
            if(used==n && incoming[i]>=2)analyse();
            return;
        }
        int demand=0;
        for(int j=i;j<v;j++) demand+=max(0,2-incoming[j]);
        if(demand>2*(n-used))return;
        int still=crossed-incoming[i];assert(still>=0);
        int room=min(n-used,5-still);
        for(int starts=max(0,2-incoming[i]);starts<=room;starts++){
            if(still+starts==1)continue;
            distribute(i,i+1,used,starts,still+starts);
        }
    }
    void distribute(int i,int low,int used,int count,int live){
        if(!count){assign(i+1,used,live);return;}
        for(int j=low;j<v;j++){
            incoming[j]++;raw[used]={i,j};
            distribute(i,j,used+1,count-1,live);
            incoming[j]--;
        }
    }
    bool width(){
        // All-pairs longest paths. Consecutive rank gaps have weight zero.
        int D[M][M]{};
        for(int i=0;i<n;i++)D[edge[i].first][edge[i].second]=1;
        for(int y=1;y<v;y++)for(int a=0;a<y;a++)for(int b=y+1;b<v;b++)
            D[a][b]=max(D[a][b],D[a][y]+D[y][b]);
        int cost=0;
        for(int i=0;i<n;i++){
            auto [a,b]=edge[i];cost+=D[a][b]*D[a][b];
        }
        return cost<11;
    }
    bool unit(){
        Vec value; value.fill(-100);
        for(int j=0;j<v;j++) if(value[j]==-100){
            value[j]=0;
            for(int k=0;k<v;k++)for(int i=0;i<n;i++){
                auto [a,b]=edge[i];
                if(value[a]!=-100&&value[b]==-100)value[b]=value[a]+1;
                if(value[b]!=-100&&value[a]==-100)value[a]=value[b]-1;
                if(value[a]!=-100&&value[b]!=-100&&value[b]!=value[a]+1)return false;
            }
        }
        return true;
    }
    void analyse(){
        all++;
        edge=raw;
        for(int i=1;i<n;i++)for(int j=i;j>0;j--){
            auto [a,b]=edge[j-1];auto [c,d]=edge[j];
            if(Pair{b,a}<=Pair{d,c})break;
            swap(edge[j],edge[j-1]);
        }
        if(!width())return;
        wide++;
        if(n>=9&&!unit())return;
        consistent++;
        DSU G;int rank=0;
        for(int i=0;i<n;i++)rank+=G.add(edge[i]);
        // Count every spanning forest directly, treating parallel copies
        // as distinct. No determinant, floating point or prime cutoff.
        int trees=0;
        for(unsigned set=0;set<(1u<<n);set++){
            if(popcount(set)!=rank)continue;
            DSU T;bool good=true;
            for(unsigned t=set;t;t&=t-1)if(!T.add(edge[countr_zero(t)])){good=false;break;}
            trees+=good;
        }
        assert(0<trees&&trees<=252);
        for(int p=2;p<=trees;p++)if(trees%p==0){
            if(p>=5)solve(p,G);
            do{trees/=p;}while(trees%p==0);
        }
    }
    int p=0;
    Vec delta{},residue{};
    void solve(int prime,DSU G){
        p=prime;
        // Endpoint values relative to a root per component. Solve an
        // affine system including the first edge normalization.
        int eq[2*M+1][M+1]{},rows=v;
        Vec components{};
        for(int j=0;j<v;j++){
            components[j]=G.find(j);
            if(components[j]==j)eq[rows++][j]=1;
        }
        for(int j=0;j<n;j++){
            auto [a,b]=edge[j];
            eq[a][a]++;eq[b][b]++;eq[a][b]--;eq[b][a]--;
        }
        eq[rows][edge[0].second]=1;eq[rows][edge[0].first]=-1;eq[rows++][v]=1;
        int pivot=0;Vec col{};col.fill(-1);
        for(int i=0;i<rows;i++)for(int j=0;j<=v;j++)eq[i][j]=(eq[i][j]%p+p)%p;
        for(int j=v-1;j>=0;j--){
            int h=pivot;while(h<rows&&!eq[h][j])++h;
            if(h==rows)continue;
            swap(eq[h],eq[pivot]);
            int inv=1;while(eq[pivot][j]*inv%p!=1){inv++;assert(inv<p);}
            for(int z=0;z<=v;z++)eq[pivot][z]=eq[pivot][z]*inv%p;
            for(int i=0;i<rows;i++)if(i!=pivot){
                int c=p-eq[i][j];
                for(int z=0;z<=v;z++)eq[i][z]=(eq[i][z]+c*eq[pivot][z])%p;
            }
            col[j]=pivot++;
        }
        for(int i=pivot;i<rows;i++)if(eq[i][v])return;
        Vec value{},shift{};
        auto offset=[&](auto&& self,int j)->void{
            if(j==v){
                for(int z=0;z<v;z++)residue[z]=(value[z]+shift[components[z]])%p;
                inspect();
            }else if(components[j]==j)for(shift[j]=0;shift[j]<p;shift[j]++)self(self,j+1);
            else self(self,j+1);
        };
        auto span=[&](auto&&self,int j)->void{
            if(j<v){
                if(col[j]<0)for(value[j]=0;value[j]<p;value[j]++)self(self,j+1);
                else self(self,j+1);
                return;
            }
            for(int a=0;a<v;a++)if(col[a]>=0){
                int h=col[a],x=eq[h][v];
                for(int t=0;t<v;t++)if(col[t]<0)x+=(p-eq[h][t])*value[t];
                value[a]=x%p;
            }
            for(int a=0;a<n;a++){
                auto [l,r]=edge[a];delta[a]=(value[r]-value[l]+p)%p;
                if(!delta[a])return;
            }
            assert(delta[0]==1);kernels++;
            offset(offset,0);
        };
        span(span,0);
    }
    void inspect(){
        // Extend a disjoint line, tracking its terminal residue.
        vector<int> masks;
        auto build=[&](auto&&self,int end,int mask,int len)->void{
            if(len>=2&&residue[end]==0)masks.push_back(mask);
            if(len==5)return;
            for(int i=0;i<n;i++){
                auto [a,b]=edge[i];
                if(a>=end&&residue[a]==(len?residue[end]:0))self(self,b,mask|(1<<i),len+1);
            }
        };
        build(build,0,0,0);
        int used=0;Vec incl,meet{};incl.fill((1<<n)-1);
        for(int m:masks){
            used|=m;
            for(int i=0;i<n;i++)if(m>>i&1)incl[i]&=m,meet[i]|=m;
        }
        if(used!=(1<<n)-1)return;
        covers++;
        if(n>=8)for(int j=0;j<n;j++)for(int k=0;k<j;k++)
            if(!(meet[j]>>k&1)&&(incl[j]&incl[k]))return;
        passed++;
        cout<<n<<" "<<v<<" "<<p;
        for(int i=0;i<n;i++)cout<<" "<<edge[i].first<<" "<<edge[i].second;
        for(int i=0;i<v;i++)cout<<" "<<residue[i];
        for(int i=0;i<n;i++)cout<<" "<<delta[i];
        sort(masks.begin(),masks.end());
        for(int m:masks)cout<<" "<<m;
        cout<<"\n";
    }
};
int main(){
    for(int n=4;n<=10;n++){
        Generator g;g.n=n;
        for(g.v=2;g.v<=n;g.v++)g.assign(0,0,0);
        cerr<<n<<" "<<g.all<<" "<<g.wide<<" "<<g.consistent<<" "<<g.kernels<<" "<<g.covers<<" "<<g.passed<<"\n";
    }
}
