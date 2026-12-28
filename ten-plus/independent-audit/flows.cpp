// Enumerate axis flows in descending edge order. The rectangle uses only
// divisors of the incoming 46-scale list, in both possible directions.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using I=long long;
using Wide=__int128;
using Row=vector<int>;
constexpr I scale=100000;
set<Row> small,half;
struct Sweep{
    bool square;
    int side,width,ceiling,unit,edges,levelLimit,amount[513]{},label[20]{};
    I charge[513]{},calls=0;
    void save(int n){
        int g=unit;
        for(int i=0;i<n;i++)g=gcd(g,label[i]);
        Row v{unit/g};
        for(int i=0;i<n;i++)v.push_back(label[i]/g);
        sort(v.begin()+1,v.end(),greater<int>());
        (square?half:small).insert(v);
    }
    // A pending demand cannot decline before its level is reached.
    void flow(int x,int levels,int due,int ceilingNow,int n,int area,I cost,bool missing){
        ++calls;
        if(cost<0||area<due||(missing&&(area<ceiling*ceiling||x>ceiling/2)))return;
        if(!due){
            if(!area){
                if(!missing && amount[side]==width)save(n);
                return;
            }
            int next=x+1;
            while(next<side&&!amount[next])++next;
            if(next==side||levels>=levelLimit)return;
            int h=next,open=0,need=0,available=0;
            I least=0;
            for(;h<side;++h)if(amount[h]){
                int maxlen=min(side-h,ceiling-int(!missing));
                int t=(amount[h]+maxlen-1)/maxlen;
                need+=t;least+=t*charge[maxlen];open++;
                if(h<=ceiling/2)available+=amount[h];
            }
            if(open+levels>levelLimit || n+need>edges || least>cost)return;
            if(missing&&available<ceiling)return;
            // Use the full remaining area and the exact upper budget,
            // enlarged by downward rounding of charges already assigned.
            if(Wide(need)*need*need*unit*unit*scale*scale>Wide(area)*cost*cost)return;
            flow(next,levels+1,amount[next],ceiling,n,area,cost,missing);
            return;
        }
        if(n>=edges)return;
        int maximum=min({due,ceilingNow,side-x,ceiling-int(!missing)});
        if(!maximum)return;
        int need=(due+maximum-1)/maximum;
        if(n+need>edges||I(due)*cost<I(need)*need*scale*unit)return;
        for(int s=maximum;s>0;s--){
            if(s*(edges-n)<due||charge[s]>cost)break;
            if(s*s>area)continue;
            bool later=missing&&s!=ceiling;
            if(later){
                // Only future demands up to the first quarter, together
                // with the unassigned current on this row, can feed a half.
                int avail=due-s+(x+s<=ceiling/2?s:0);
                for(int h=x+1;h<=ceiling/2&&avail<ceiling;h++)avail+=amount[h];
                if(avail<ceiling)continue;
            }
            label[n]=s;amount[x+s]+=s;
            flow(x,levels,due-s,s,n+1,area-s*s,cost-charge[s],later);
            amount[x+s]-=s;
        }
    }
    void solve(int Q,int mode){
        square=mode==0;ceiling=Q/2;
        side=mode==1?Q/2:Q;
        width=mode==2?Q/2:Q;
        unit=square?Q:Q/2;edges=square?16:13;levelLimit=square?9:7;
        for(int i=1;i<=ceiling;i++)charge[i]=scale*unit/i;
        flow(0,1,width,ceiling,0,side*width,scale*(square?72:34),square);
    }
};
set<Row> read(const string&path,bool normalized){
    set<Row> entries;ifstream file(path);assert(file);string line;
    while(getline(file,line)){
        istringstream f(line);int x,g=0;Row r;
        while(f>>x)g=gcd(g,x),r.push_back(x);
        if(normalized)for(auto&a:r)a/=g;
        entries.insert(r);
    }
    return entries;
}
int main(int argc,char**argv){
    assert(argc==4);
    string p=argv[1],ref=argv[2];bool single=stoi(argv[3]);
    set<int> grids;
    for(auto r:read(p+"/remaining-high.txt",false))if(r[0]%2==0)grids.insert(r[0]);
    if(single){
        grids.clear();
        for(auto r:read(p+"/boards.txt",false))grids.insert(r[0]);
        for(auto t:read(ref+"/tight3.txt",false))if(t[0]%2==0)
            assert(any_of(grids.begin(),grids.end(),[&](int q){return q%t[0]==0;}));
    }else{
        auto tmp=grids;
        for(int q:tmp)for(int Q:tmp)if(q<Q&&Q%q==0)grids.erase(q);
    }
    for(int q:grids){
        assert(q>=4&&q<=512&&!(q%2));
        I total=0;
        for(int j=single?0:1;j<=(single?0:2);j++){
            Sweep z{};z.solve(q,j);total+=z.calls;
        }
        cerr<<q<<" "<<total<<" normalized "<<(single?half:small).size()<<endl;
    }
    auto expected=read(ref+(single?"/single.txt":"/rectangle.txt"),true);
    auto& found=single?half:small;
    for(auto& v:found){for(int e:v)cout<<e<<" ";cout<<endl;}
    assert(found==expected);
}
