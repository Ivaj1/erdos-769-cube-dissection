// Separate inventory generator. Consume small tables as data. No linkage
// to the published generator. Emit sorted little-endian inventory records.
#include "moments.hpp"
#ifdef NDEBUG
#error Assertions required
#endif
using Vec=vector<int>;
using Record=array<uint16_t,19>;
string refs,older;
vector<Vec> rows(string path){
    ifstream f(path);assert(f);string line;vector<Vec> v;
    while(getline(f,line)){istringstream in(line);Vec a;int k;while(in>>k)a.push_back(k);v.push_back(a);}
    return v;
}
int cap(int b){return b<=3?37:b<=5?35:b==6?33:b<=10?32:0;}
struct Lift{
    int f,C,t,mask;
    Vec x;
};
vector<Lift> small,halves;
map<pair<int,int>,int> threshold;
map<pair<int,Vec>,vector<Vec>> table;
struct Test{
    int d,T;
    vector<pair<int,Vec>> options;
};
set<Record> output;
struct Search{
    int q,q0,idx,h,H,B;
    Vec old;
    Divisors D;
    vector<Test> tests;
    int a[9]{},n[9]{},limit[9]{},reserved[1025]{};
    I power[9]{},step[9]{};
    long long paths=0,sets=0,solved=0;
    Search(int Q,int base,int family,int split,Vec sides):
        q(Q),q0(base),idx(family),h(split),H(Q-Q/base*sides.front()),B(base-sides.back()),old(sides),D(Q){
        for(int d:D.divs)if((q/q0)%d==0){
            int b=(q/q0/d)*B;
            Test t{d,cap(b),{}};
            if(t.T)for(auto &w:small){
                if(d%w.f||w.C>b)continue;
                if(q0<=6&&q/q0==d&&!(w.mask>>(idx-1)&1))continue;
                Vec y;
                for(int u:w.x)y.push_back(u*(d/w.f));
                t.options.emplace_back(max(w.t,threshold.at({int(y.size()),w.f})),y);
            }
            tests.push_back(move(t));
        }
    }
    bool intermediate(){
        for(auto&t:tests){
            int d=t.d,c=0;
            for(int j=0;j<9;j++)if(a[j]%d)c+=n[j];
            if(c<8||c>37||(c<=12&&d!=2))return false;
            bool ok=false;
            if(c<=t.T){
                for(auto& [lo,y]:t.options)if(lo<=c){
                    size_t i=0;
                    for(int j=0;j<9&&i<y.size();++j)if(a[j]==y[i]){
                        int k=n[j];while(k--&&i<y.size()&&y[i]==a[j])++i;
                    }
                    if(i==y.size()){ok=true;break;}
                }
            }else{
                for(int j=0;j<9;j++)if(n[j]>=4&&2*(a[j]%d)==d)ok=true;
                if(!ok)for(auto&[p,mincost]:threshold){
                    auto [m,f]=p;if(m<=5||d%f||mincost>c)continue;
                    int tail=0;
                    for(int j=0;j<9;j++)if(a[j]%(d/f))tail+=n[j];
                    if(c-tail<m)continue;
                    if(d!=f&&(tail<8||(tail<=12&&d/f!=2)))continue;
                    ok=true;break;
                }
            }
            if(!ok)return false;
        }
        return true;
    }
    void found(){
        I area=0;int o=0,s=0;
        for(int k=0;k<9;k++){
            area+=sqr(a[k])*n[k];
            if(a[k]%2)o+=n[k],s=a[k];
        }
        if(area<2*sqr(q))return;
        if(q%2==0&&o<16&&(o!=8||reserved[2*s]))return;
        if(!intermediate()||!D.passes(9,a,n))return;
        Record v{};v[0]=q;for(int j=0;j<9;j++)v[2*j+1]=a[j],v[2*j+2]=n[j];
        output.insert(v);
    }
    // Actual volume for the extra copies, with consecutive bounds and
    // a gcd on the differences of adjacent volumes in the suffix.
    void distribute(int i,int left,I rem,int placed){
        if(placed>limit[i]||rem<left*power[8]||rem>left*power[i])return;
        if((rem-left*power[8])%step[i])return;
        if(i==7){
            int k=(rem-left*power[8])/step[7];
            if(placed+k>limit[7])return;
            n[7]+=k;n[8]+=left-k;
            found();
            n[8]-=left-k;n[7]-=k;
            return;
        }
        I gap=rem-left*power[i+1];
        int low=gap<=0?0:1+(gap-1)/(power[i]-power[i+1]);
        int high=min<I>(limit[i]-placed,(rem-left*power[8])/(power[i]-power[8]));
        for(int k=high;k>=low;k--){
            n[i]+=k;distribute(i+1,left-k,rem-k*power[i],placed+k);n[i]-=k;
        }
    }
    void stock(const int *labels,int extra,I rem){
        ++sets;
        int even=0,thirds=0,total=0,oddSize=0;I floor=0;
        for(int i=0;i<9;i++){
            int s=labels[i];a[i]=s;int k=n[i]=reserved[s];total+=k;
            if(total>vol(q/s))return;
            if(!(s%2))even+=k;else oddSize=s;
            if(!(s%3))thirds+=k;
        }
        if(even>31 && !(q%2)){
            if(q>256||even>39||total-even>8||reserved[2*oddSize])return;
            for(int s:a)if(s%2&&s!=oddSize)return;
        }
        if(!(q%3)&&thirds>20){
            if(thirds>27)return;
            bool hit=false;
            for(int s:a)if(s%3&&reserved[2*s]&&reserved[s]+extra>=5)hit=true;
            if(!hit)return;
        }
        if(4*a[0]<=q||9*a[1]<=q)return;
        for(int i=0;i<9;i++){
            int s=a[i];
            power[i]=vol(s);int maxcount=min<I>(47,vol(q/s));
            if(q==2*s)maxcount=min(maxcount,h?h:6);
            if(!i&&q==3*s)maxcount=24;
            floor+=n[i];limit[i]=maxcount-floor;
            if(limit[i]<0)return;
        }
        step[8]=0;
        for(int i=7;i>=0;--i)step[i]=gcd(step[i+1],power[i]-power[i+1]);
        ++solved;distribute(0,extra,rem,0);
    }
    // Choose the free labels in descending order, interleaving them with
    // the forced ones to avoid sorting every completed inventory.
    int labels[9]{};
    void fill(const Vec& fixed,int j,int k,int maxs,int extra,I V){
        int missing=9-k-(int(fixed.size())-j);
        if(!missing){
            copy(fixed.begin()+j,fixed.end(),labels+k);
            stock(labels,extra,V);return;
        }
        for(int s=maxs;s>=missing;--s){
            while(j<int(fixed.size())&&fixed[j]>s){labels[k++]=fixed[j++];}
            if(reserved[s]||vol(s)>V)continue;
            labels[k]=s;reserved[s]=1;
            fill(fixed,j,k+1,s-1,extra,V-vol(s));
            reserved[s]=0;
        }
    }
    using Seed=array<unsigned short,14>;
    vector<Seed> records;
    void extend(int g,int left,I V,int num,Vec& path){
        if(left<9-num||num>9||V<0)return;
        int d=q/g,b=B*(g/q0);
        if(d==1){
            Seed r{};int k=0;
            Vec code=path;sort(code.begin(),code.end());
            for(int v:code)if(k&&r[k-2]==v)++r[k-1];else{
                assert(k<14);r[k++]=v;r[k++]=1;
            }
            records.push_back(r);paths++;return;
        }
        if(left<8||(d==3&&left<20)||(left<16&&(d!=2||q>256)))return;
        auto take=[&](int f,const Vec& y,int mult){
            if(d%f||int(y.size())>left)return;
            int factor=d/f*mult,nxt=num;I cost=0;int last=0;
            for(int u:y){
                int v=u*factor;
                if(v>H)return;
                assert(v%d);
                if(last!=v)++nxt;
                last=v;cost+=vol(v);
            }
            if(cost>V||nxt>9)return;
            for(int u:y)path.push_back(u*factor);
            extend(g*f,left-y.size(),V-cost,nxt,path);
            path.resize(path.size()-y.size());
        };
        if(left<=cap(b)){
            for(auto& x:small)if(x.C<=b&&x.t<=left)take(x.f,x.x,1);
        }else{
            assert(left<=30);
            static const vector<Lift> patterns={
                {2,0,8,0,{1,1,1,1}}, {3,0,17,0,{2,1,1,1,1,1}},
                {4,0,22,0,{2,2,2,1,1,1,1}}, {4,0,30,0,{3,1,1,1,1,1,1,1}},
                {5,0,30,0,{3,2,2,2,1,1,1,1}}, {3,0,27,0,{1,1,1,1,1,1,1,1,1}}};
            for(auto& x:patterns)if(x.t<=left&&d%x.f==0)
                for(int i=1;i<=b;i++)if(gcd(i,x.f)==1)take(x.f,x.x,i);
            if(left>=29){
                assert(b<=(left==29?15:12));
                for(auto& x:halves)if(x.C<=b&&x.t<=left)take(x.f,x.x,1);
            }
        }
    }
    void process(Vec initial){
        int free=47;I V=vol(q);Vec path,fixed;
        for(int i=0;i<int(old.size());++i){
            int y=old[i]*(q/q0);reserved[y]=initial[i];free-=initial[i];V-=initial[i]*vol(y);fixed.push_back(y);
        }
        records.clear();
        extend(q0,free,V,old.size(),path);
        sort(records.begin(),records.end());
        records.erase(unique(records.begin(),records.end()),records.end());
        for(auto&r:records){
            Vec f=fixed;int count=free;I v=V;
            for(int i=0;i<14&&r[i];i+=2){
                assert(!reserved[r[i]]);
                reserved[r[i]]=r[i+1];count-=r[i+1];v-=r[i+1]*vol(r[i]);
                f.insert(lower_bound(f.begin(),f.end(),int(r[i]),greater<>()),r[i]);
            }
            if(count>=9-int(f.size()))fill(f,0,0,H,count-9+f.size(),v);
            for(int y:f)if(y% (q/q0))reserved[y]=0;
        }
        for(int y:fixed)reserved[y]=0;
    }
};
int main(int argc,char**argv){
    assert(argc==6&&endian::native==endian::little);
    refs=string(argv[1])+"/";older=string(argv[2])+"/";
    int idx=atoi(argv[4]),h=atoi(argv[5]);
    for(auto&v:rows(argv[3])){
        Vec s,n;
        for(int i=2;i<int(v.size());i+=2)s.push_back(v[i]),n.push_back(v[i+1]);
        table[{v[0],s}].push_back(n);
    }
    for(auto&v:rows(refs+"thresholds.txt"))threshold[{v[0],v[1]}]=v[2];
    auto read=[&](string file,vector<Lift>&to){
        for(auto&v:rows(refs+file)){
            Lift x{v[2],v[1],(v[3]+9999)/10000,v[0],Vec(v.begin()+4,v.end())};to.push_back(x);
        }
    };
    read("exact.txt",small);read("best8.txt",halves);
    auto [support,stock]=*next(table.begin(),idx-1);
    auto [base,s]=support;
    if(h){
        // Fix the actual half count, then minimize only other requirements.
        erase_if(stock,[&](Vec&v){if(v[0]>h)return true;v[0]=h;return false;});
    }
    sort(stock.begin(),stock.end());stock.erase(unique(stock.begin(),stock.end()),stock.end());
    set<int> grids;
    for(auto&v:rows(older+"remaining.txt"))if(v[0]==idx)grids.insert(v.begin()+1,v.end());
    I paths=0,sets=0;
    for(auto&v:rows(refs+"integrated.txt")){
        int q=v[0];if(q<16||v[1]<9||!grids.count(q))continue;
        assert(q%base==0);
        Search P(q,base,idx,h,s);
        for(auto a:stock){
            if(2*s.front()==base&&a.front()>6)continue;
            if(any_of(stock.begin(),stock.end(),[&](const Vec&b){
                if(a==b)return false;
                for(int j=0;j<int(a.size());++j)if(a[j]<b[j])return false;
                return true;
            }))continue;
            P.process(a);
        }
        paths+=P.paths;sets+=P.sets;
    }
    for(const auto&r:output)cout.write(reinterpret_cast<const char*>(r.data()),38);
    cerr<<idx<<" "<<h<<" "<<paths<<" "<<sets<<" "<<output.size()<<"\n";
}
