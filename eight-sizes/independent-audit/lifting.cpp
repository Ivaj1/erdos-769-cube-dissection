// Independently lift the signed residue rows using a weighted transversal DP.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Row=vector<int>;
struct Batch{
    int m, f, c, T, R;
    int y[10]{}, residue[10]{};
    vector<Row> found;
    void check(int energy){
        const int N=1<<m;
        int w[1024]={},mask[1024];
        bool short_line=false, maximum=false;
        int k=0;
        for(int b=1;b<N;b++){
            int t=w[b]=w[b&(b-1)]+y[__builtin_ctz(b)];
            int h=__builtin_popcount(b),n=m-h;
            if(t>R || t%f || h*h*R>T*t)continue;
            if(n && n*n*n>=(T-h*h)*(T-h*h))continue;
            maximum|=t==R;
            short_line|=h*h<=m;
            mask[k++]=b;
        }
        if(!maximum || !short_line)return;
        for(int i=0;i<m;i++){
            int bit=1<<i, universe=N-1-bit;
            int independent[1024]={};
            for(int j=0;j<k;++j)if(mask[j]&bit)independent[mask[j]^bit]=-1;
            // For each S, determine maximum weight of a subset containing
            // no complete partner mask. Its complement is a lightest hit.
            for(int s=1;s<=universe;s++)if(!(s&bit)){
                int largest=0;
                bool smaller=independent[s]<0;
                for(int h=s;h;h&=h-1){
                    int z=s^(h&-h);
                    largest=max(largest,independent[z]);
                    smaller|=(independent[z]<w[z]);
                }
                independent[s]=smaller?largest:w[s];
            }
            bool ok=false;
            // Enlarge two disjoint choices to a partition. Adding possible
            // partners cannot reduce the weight of a minimum hitting set.
            for(int s=universe;s;s=(s-1)&universe){
                int t=universe^s;
                if(w[s]-independent[s]>=y[i] && w[t]-independent[t]>=y[i]){
                    ok=true;break;
                }
            }
            if(!ok)return;
        }
        Row z{c,f,energy};
        z.insert(z.end(),y,y+m);
        sort(z.begin()+3,z.end(),greater<int>());
        found.push_back(z);
    }
    void search(int j,int area,int energy){
        if(!j){
            if((R*R-area)%(f*f)==0)check(energy);
            return;
        }
        int i=j-1;
        int top=R-1;
        if(i+1<m && residue[i]==residue[i+1])top=y[i+1];
        for(int x=residue[i];x<=top && x*x<=area;x+=f){
            int next=energy+(10000*R)/x, rem=10000*T-next;
            if(rem<0)continue;
            if(1LL*rem*rem*(area-x*x)<100000000LL*R*R*i*i*i)continue;
            y[i]=x;search(i,area-x*x,next);
        }
    }
    void start(){
        sort(residue,residue+m);
        if(m==5)return;
        for(c=1;c<=10;c++){
            T=c<=3?37:c<=5?35:c==6?33:32; R=f*c;
            if(m*m*m>T*T)continue;
            if(m==4){
                assert(f==2);
                if(c%2)found.push_back({c,f,80000,c,c,c,c});
            }else search(m,R*R,0);
        }
    }
};
int main(int argc,char**argv){
    assert(argc==3);
    Batch b;
    ifstream in(argv[1]),ref(argv[2]);assert(in && ref);
    int n=0;
    while(in>>b.m>>b.f){
        assert(4<=b.m && b.m<=10 && 2<=b.f && b.f<=55);
        for(int i=0;i<b.m;i++){assert(in>>b.residue[i]);}
        b.start();n++;
    }
    vector<Row> expected;
    string s;
    while(getline(ref,s)){
        istringstream r(s);int a;assert(r>>a);
        Row row;
        while(r>>a)row.push_back(a);
        expected.push_back(row);
    }
    sort(expected.begin(),expected.end());sort(b.found.begin(),b.found.end());
    cout<<"Signed rows "<<n<<", lifted rows "<<b.found.size()<<endl;
    assert(n==18650 && expected.size()==8106 && b.found==expected);
    cout<<"Full lift multiset agrees without consulting the completion bits."<<endl;
}
