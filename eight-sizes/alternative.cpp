// A separate exclusion check for integer profiles, Ivaj with OpenAI Codex.
// Compile with assertions. All visit limits return "keep".
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using L = long long;
using Mask = uint64_t;
constexpr int MAX = 8;
using Counts = array<int,MAX>;
using List = vector<Counts>;
L sq(L x){return x*x;}
L cube(L x){return x*x*x;}
int planeLimit=0,boxLimit=0;
#ifdef REFINE
constexpr int Plane=6000, Box=150000;
#else
constexpr int Plane=1500, Box=25000;
#endif
struct Pattern {int q;vector<pair<int,int>> counts;};
vector<Pattern> triples;

struct Board {
    int q,d;
    Counts side{},stock{};
    // Select every initial set whose lower multiplicities are available.
    vector<unsigned> initial() const {
        vector<unsigned> result;
        for(const auto& t:triples)if(q%t.q==0){
            unsigned m=0;
            for(auto [a,b]:t.counts){
                auto it=find(side.begin(),side.begin()+d,a*(q/t.q));
                if(it==side.begin()+d || stock[it-side.begin()]<b){m=0;break;}
                m|=1U<<(it-side.begin());
            }
            if(m && find(result.begin(),result.end(),m)==result.end())result.push_back(m);
        }
        return result;
    }

    // List the possible labels crossing an entire line or plane.
    List parts(int power) const {
        List rows; Counts v{},weights{},cap{},rest{},div{};
        for(int i=d-1;i>=0;i--){
            weights[i]=power==1?side[i]:side[i]*side[i];
            cap[i]=q/side[i];if(power==2)cap[i]*=cap[i];
            rest[i]=stock[i]*weights[i]+(i+1==d?0:rest[i+1]);
            div[i]=gcd(weights[i],i+1==d?0:div[i+1]);
        }
        auto gen=[&](auto&& self,int i,int used,int left)->void{
            if(i==d){if(!left)rows.push_back(v);return;}
            if(rest[i]<left || left%div[i])return;
            int hi=min({cap[i]-used,stock[i],left/weights[i]});
            int start=i+1==d?left/weights[i]:0;
            for(int x=start;x<=hi;x++){
                v[i]=x;self(self,i+1,used+x,left-x*weights[i]);
            }
        };
        gen(gen,0,0,power==1?q:q*q);return rows;
    }

    // Repeated sums for residue classes, using binary powering.
    // A sum exceeding the target never contributes to the target.
    static Mask sums(Mask a,Mask b){
        Mask z=0;
        while(b){int j=__builtin_ctzll(b);z|=(a<<j);b&=b-1;}
        return z;
    }
    static Mask power(Mask a,int k){
        Mask b=1;
        for(;k;k>>=1,a=sums(a,a))if(k&1)b=sums(a,b);
        return b;
    }
    bool residues(List& rows,int axes) const {
        size_t size;
        do{
            size=rows.size();if(!size)return false;
            for(int i=0;i<d;i++){
                int a=q/side[i],b=(q+side[i]-1)/side[i];
                Mask present=0,good=0;
                for(const auto& row:rows)present|=Mask(1)<<row[i];
                int prev=0;
                for(int n: {axes==1?a:a*a,axes==1?b:a*b,axes==1?b:b*b}){
                    if(n==prev)continue;
                    prev=n;
                    Mask reach=power(present,n-1);
                    bool possible=false;
                    for(Mask h=present;h;h&=h-1){
                        int x=__builtin_ctzll(h);
                        if(reach&(Mask(1)<<(stock[i]-x))){good|=Mask(1)<<x;possible=true;}
                    }
                    if(!possible)return false;
                }
                if(good!=present){
                    rows.erase(remove_if(rows.begin(),rows.end(),[&](const auto& v){
                        return !(good&(Mask(1)<<v[i]));}),rows.end());
                    if(rows.empty())return false;
                }
            }
        }while(size>rows.size());
        return true;
    }

    // Lower bound for the incidence of one label on lines through each
    // tile of another. Each other cube can contribute in at most one axis.
    bool linesOK(const List& lines) const {
        for(int a=0;a<d;a++){
            Counts least;least.fill(100);
            for(const auto& v:lines)if(v[a]){
                for(int b=0;b<d;b++)least[b]=min(least[b],v[b]);
            }
            if(least[a]==100)return false;
            for(int b=0;b<d;b++){
                if(3*sq(side[a])*(least[b]-(a==b))>sq(min(side[a],side[b]))*(stock[b]-(a==b)))return false;
            }
        }
        return true;
    }

    // On a single section, try filling the bottom-left uncovered unit
    // cell. Test horizontal and vertical vacancies by subset sums.
    static bool square(int q,int d,Counts side,Counts left){
        int steps=0;
        vector<int> h(q);
        auto go=[&](auto&& self,int remaining)->bool{
            if(!remaining)return true;
            if(++steps>Plane){++planeLimit;return true;}
            int y=*min_element(h.begin(),h.end());
            int x=find(h.begin(),h.end(),y)-h.begin();
            int end=x+1;while(end<q && h[end]==y)++end;
            int width=end-x;
            if(q<=63){
                Mask can=1;
                for(int i=0;i<d;i++)for(int j=0;j<left[i];j++)can|=can<<side[i];
                if(!(can>>width&1))return false;
                for(int z:h)if(!(can>>(q-z)&1))return false;
            }
            for(int i=0;i<d;i++)if(left[i] && side[i]<=width && side[i]+y<=q){
                int s=side[i];
                --left[i];fill_n(h.begin()+x,s,y+s);
                bool ok=self(self,remaining-1);
                ++left[i];fill_n(h.begin()+x,s,y);
                if(ok)return true;
            }
            return false;
        };
        return go(go,accumulate(left.begin(),left.end(),0));
    }
    bool squareOK(const Counts& row) const {
        // Remove the gcd of active sides and board by the prefix lemma.
        static unordered_map<string,bool> memo;
        int g=q;
        for(int i=0;i<d;i++)if(row[i])g=gcd(g,side[i]);
        string key;
        auto put=[&](int a){key+=char(a&255);key+=char(a>>8);};
        put(q/g);
        Counts s{},n{};
        int k=0;
        for(int i=0;i<d;i++)if(row[i]){
            s[k]=side[i]/g;n[k]=row[i];
            put(s[k]);put(n[k]);k++;
        }
        auto it=memo.find(key);
        if(it!=memo.end())return it->second;
        if(memo.size()>1500000)memo.clear();
        return memo.emplace(key,square(q/g,k,s,n)).first->second;
    }
    // At each unit layer store the starts still contributing in one
    // string per size. All counts are below 64.
    bool schedule(const List& layers,int budget=Box) const {
        array<string,MAX> old;
        Counts left=stock;
        int steps=0;
        unordered_set<string> bad;
        auto step=[&](auto&& self,int z)->bool{
            if(z==q)return left==Counts{};
            if(++steps>budget){++boxLimit;return true;}
            Counts live{};
            string key;key+=char(z&255);key+=char(z>>8);
            for(int i=0;i<d;i++){
                key+=char(left[i]);key+=old[i];
                for(char c:old[i])live[i]+=int(c);
            }
            if(bad.count(key))return false;
            for(const auto& v:layers){
                bool fits=true;
                for(int i=0;i<d;i++)if(v[i]<live[i] || v[i]-live[i]>left[i] ||
                    (v[i]>live[i] && z+side[i]>q)){fits=false;break;}
                if(!fits)continue;
                auto saved=old;
                for(int i=0;i<d;i++){
                    int b=v[i]-live[i];left[i]-=b;
                    old[i]+=char(b);
                    if(int(old[i].size())==side[i])old[i].erase(0,1);
                }
                if(self(self,z+1))return true;
                old.swap(saved);
                for(int i=0;i<d;i++)left[i]+=v[i]-live[i];
            }
            bad.insert(move(key));
            return false;
        };
        return step(step,0);
    }
    static unsigned mask(const Counts& v){
        unsigned result=0;
        for(int i=0;i<MAX;i++)if(v[i])result|=1U<<i;
        return result;
    }
    // When a cross section is fixed, all lines in it in either
    // direction use this same multiset of tiles, counted by thickness.
    bool inPlane(const Counts& p,const List& axial) const {
        List w;
        for(auto& v:axial){
            bool fits=true;
            for(int i=0;i<d;i++)if(v[i]>p[i])fits=false;
            if(fits)w.push_back(v);
        }
        Board thin=*this;thin.stock=p;
        if(!thin.residues(w,1))return false;
        for(int a=0;a<d;a++)if(p[a]){
            Counts lo;lo.fill(100);
            for(auto& v:w)if(v[a])for(int i=0;i<d;i++)lo[i]=min(lo[i],v[i]);
            if(lo[a]==100)return false;
            for(int i=0;i<d;i++){
                if(2*side[a]*(lo[i]-(a==i))>min(side[i],side[a])*(p[i]-(a==i)))return false;
            }
        }
        return thin.schedule(w,450);
    }
    bool check() const {
        auto masks=initial();
#ifdef REDUCED
        // After deleting the seven halves a raw inventory may already
        // fail to support any of the necessary triples for 40 tiles.
        if(masks.empty())return false;
#else
        assert(!masks.empty());
#endif
        List lines=parts(1);
        if(!residues(lines,2) || !linesOK(lines))return false;
        List layers=parts(2);
        if(!residues(layers,1))return false;
        for(unsigned m:masks){
            List axial,cross;
            for(auto& l:lines){
                auto support=mask(l);
                if(support&m)axial.push_back(l);
                if(!(support&~m))cross.push_back(l);
            }
            if(cross.empty() || !residues(axial,2) || !linesOK(axial))continue;
            List allow;
            for(auto& p:layers){
                bool ok=false;
                // Two crossing lines of initial lengths, sharing one cube.
                for(auto& a:cross){
                    for(auto& b:cross){
                        int missing=0;
                        if(!(mask(a)&mask(b)))continue;
                        for(int i=0;i<d;i++){
                            if(max(a[i],b[i])>p[i]){missing=2;break;}
                            missing+=max(0,a[i]+b[i]-p[i]);
                        }
                        if(missing<=1){ok=true;break;}
                    }
                    if(ok)break;
                }
                if(ok)allow.push_back(p);
            }
            if(!residues(allow,1))continue;
#ifdef REFINE
            allow.erase(remove_if(allow.begin(),allow.end(),[&](auto& p){return !inPlane(p,axial);}),allow.end());
            if(!residues(allow,1))continue;
#endif
            allow.erase(remove_if(allow.begin(),allow.end(),[&](auto& p){return !squareOK(p);}),allow.end());
            if(residues(allow,1) && schedule(allow))return true;
        }
        return false;
    }
};
int main(int argc,char** argv){
    assert(argc>2);
    string line;
    ifstream in(argv[1]);assert(in);
    while(getline(in,line)){
        istringstream r(line);int q,c,x,n;r>>q>>c;
        Pattern t{q,{}};
        while(r>>x>>n)t.counts.push_back({x,n});
        triples.push_back(t);
    }
    assert(triples.size()==138);
    for(int a=2;a<argc;a++){
        ifstream f(argv[a]);assert(f);
        int k=0,kept=0;
        while(getline(f,line)){
            istringstream r(line);
            Board b{};r>>b.q;assert(1<b.q && b.q<4096);
            L vol=0;
            int x,n;
            while(r>>x>>n){
                assert(b.d<MAX && 0<n && n<64 && x>0 && x<b.q && (!b.d||x<b.side[b.d-1]));
                b.side[b.d]=x;b.stock[b.d]=n;b.d++;vol+=cube(x)*n;
            }
            assert(vol==cube(b.q));
            if(b.check()){cout<<line<<'\n';kept++;}
            ++k;
            if(k%25000==0)cerr<<"tested "<<k<<" retained "<<kept<<endl;
        }
        cerr<<argv[a]<<" "<<k<<" retained "<<kept<<" cumulative square limits "<<planeLimit<<" cube limits "<<boxLimit<<endl;
    }
}
