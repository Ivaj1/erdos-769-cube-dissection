// Integer inventories for the four small grids. Assign lengths upwards and
// solve for the last two counts. Check all triple supports by direct comparison.
#include "moments.hpp"
#ifdef NDEBUG
#error Assertions required
#endif
using Inventory=vector<int>;
using Support=pair<int,Inventory>;
using List=vector<pair<int,int>>;
// Volume suffix DP. The third index is a lower bound on the number
// of distinct sizes, with no geometric pruning in this table.
static bitset<13825> possible[17][48][11];
struct Checker{
    int Q,U,n[32]{},cube[32]{};
    I visited=0,supported=0,good=0,pairs=0,only=0;
    vector<pair<int,List>> need;
    set<Inventory> expected;
    Divisors D;
    Checker(int q,string tri,string ref):Q(q),U(q-9),D(q){
        for(int i=1;i<=U;i++)cube[i]=vol(i);
        for(auto &layer:possible)for(auto &stock:layer)for(auto &entry:stock)entry.reset();
        possible[U+1][0][0].set(0);
        for(int i=U;i;i--)for(int t=0;t<=47;t++)
            for(int k=0;k<=min({10,t,U+1-i});k++)
                for(int m=0;m<=t&&m*cube[i]<=vol(Q);m++)
                    possible[i][t][k] |= possible[i+1][t-m][max(0,k-(m>0))] << (m*cube[i]);
        ifstream data(tri);assert(data);string line;
        map<Support,vector<List>> table;
        while(getline(data,line)){
            istringstream in(line);int h,b,s,c;in>>h>>b;Inventory len;List v;
            while(in>>s>>c){v.emplace_back(s,c);len.push_back(s);}
            table[{h,len}].push_back(v);
        }
        int j=0;
        for(auto& [key,stock]:table){
            ++j;if(Q%key.first)continue;
            for(auto v:stock){
                for(auto& [s,c]:v)s*=Q/key.first;
                need.emplace_back(j,v);
            }
        }
        ifstream file(ref+(q==24?"/tiny24.txt":"/tiny.txt"));assert(file);
        while(getline(file,line)){
            istringstream in(line);int t,a;in>>t;if(t!=Q)continue;
            Inventory v;while(in>>a)v.push_back(a);
            assert(expected.insert(v).second);
        }
    }
    void accept(){
        int maxside=0;
        for(int i=U;i;i--)if(n[i]){
            if(maxside && i+maxside>Q)return;
            maxside=max(i,maxside);
        }
        visited++;
        int hits=0;
        for(auto&[j,V]:need){
            bool ok=true;
            for(auto [s,c]:V)if(n[s]<c){ok=false;break;}
            if(ok){assert(j<31);hits|=1<<j;}
        }
        if(!hits)return;
        supported++;
        int d=Q,k=0,a[32],b[32];Inventory row;
        for(int i=U;i;i--)if(n[i]){
            assert(k<12);d=gcd(d,i);a[k]=i;b[k++]=n[i];
            row.push_back(i);row.push_back(n[i]);
        }
        assert(k<=12);
        if(d>1||!D.passes(k,a,b))return;
        assert(expected.erase(row)==1);
        good++;int h=popcount(unsigned(hits&~7));pairs+=h;only+=!h;
    }
    void choose(int i,int left,int space,int labels){
        if(!left){if(!space&&labels>=10)accept();return;}
        if(i>U||labels+min(left,U-i+1)<10||space<cube[i]*left||space>cube[U]*left)return;
        if(left>vol(Q/i))return;
        if(!possible[i][left][max(0,10-labels)].test(space))return;
        if(i==U){
            if(space==left*cube[i]&&labels>=9){n[i]=left;accept();n[i]=0;}
            return;
        }
        if(i+1==U){
            int delta=cube[U]-cube[i],v=space-left*cube[i];
            if(v%delta)return;
            int b=v/delta,a=left-b;
            if(b>vol(Q/U)||labels+(a>0)+(b>0)<10||(a&&b&&U+i>Q))return;
            n[U]=b;n[i]=a;accept();n[U]=n[i]=0;return;
        }
        // If some smaller length > Q/2 has been selected it must have
        // been the last label. Otherwise any larger side is at most Q-j.
        for(int t=0;t<=left&&t*cube[i]<=space;t++){
            if(t&&2*i>Q&&left>t)break;
            if(t&&i>Q/2){
                bool bad=false;for(int j=1;j<i;j++)if(n[j]&&i+j>Q)bad=true;
                if(bad)break;
            }
            n[i]=t;choose(i+1,left-t,space-t*cube[i],labels+(t>0));n[i]=0;
        }
    }
};
int main(int argc,char**argv){
    assert(argc==3);long long total=0,pairs=0,only=0;
    for(int q:{20,21,22,24}){
        Checker x(q,argv[1],argv[2]);x.choose(1,47,vol(q),0);
        cout<<q<<" inventories "<<x.visited<<" supported "<<x.supported<<" retained "<<x.good<<" pairs "<<x.pairs<<" uniform only "<<x.only<<endl;
        assert(x.expected.empty());
        assert((q==20 && x.visited==15697 && x.supported==84 && x.good==3)
            || (q==21 && x.visited==158976 && x.supported==535 && x.good==249)
            || (q==22 && x.visited==341860 && x.supported==278 && x.good==81)
            || (q==24 && x.visited==3225601 && x.supported==27508 && x.good==4935));
        total+=x.good;pairs+=x.pairs;only+=x.only;
    }
    assert(total==5268&&pairs==5714&&only==23);
}
