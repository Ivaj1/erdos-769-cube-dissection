// A volume reachability table for the corrected grid rows. No search cutoff,
// projection caps, cost test, loss test or short-tuple table from the generator.
#include "moments.hpp"
#ifdef NDEBUG
#error Enable assertions
#endif
struct Recount{
    int k,q,f,r,bins[121]{};
    vector<int> a;
    vector<vector<vector<unsigned long long>>> dp;
    Divisors dv;
    I leaves=0,active=0,moments=0;
    explicit Recount(int q):q(q),dv(q){}
    void test(){
        leaves++;
        int x[48],m[48],n=0;
        for(int i=1;i<q;i++)if(bins[i])x[n]=i,m[n++]=bins[i];
        if(n>r||n<(k==40?9:10))return;
        for(int d:dv.divs){
            int count=k;
            for(int i=d;i<q;i+=d)count-=bins[i];
            if(count<16||(d%3==0&&count<20)||(d%4==0&&count<22))return;
        }
        active++;
        if(!dv.passes(n,x,m))return;
        moments++;
        cout<<k<<" "<<q<<" "<<f;
        for(int i=n;i--;)cout<<" "<<x[i]<<" "<<m[i];
        cout<<"\n";
    }
    void expand(int i,int count,int room){
        if(!count){assert(room==0);test();return;}
        for(;i>0;i--){
            int x=a[i-1],v=room-x*x*x;
            if(v>=0&&(dp[i][count-1][v/64]>>(v%64)&1)){
                bins[x]++;expand(i,count-1,v);bins[x]--;
            }
        }
    }
    void run(istream& in){
        int n,h,u;in>>f>>r>>n;
        int room=q*q*q,left=k;
        while(n--){int s,c;in>>s>>c;assert(0<s&&s<q&&c>0&&!bins[s]);bins[s]=c;room-=c*s*s*s;left-=c;}
        in>>h;
        while(h--){int s,c;in>>s>>c;}
        in>>u;
        while(u--){int s;in>>s;assert(s>0&&s<q);a.push_back(s);}
        assert(in&&left>=0&&room>=0&&is_sorted(a.begin(),a.end()));
        int blocks=1+room/64;
        dp.assign(a.size()+1,vector<vector<unsigned long long>>(left+1,vector<unsigned long long>(blocks)));
        dp[0][0][0]=1;
        for(int i=1;i<=(int)a.size();i++){
            int v=vol(a[i-1]),base=v/64,change=v%64;
            dp[i]=dp[i-1];
            for(int j=1;j<=left;j++)
                for(int b=base;b<blocks;b++){
                    auto& old=dp[i][j-1];
                    dp[i][j][b]|=old[b-base]<<change;
                    if(change&&b>base)dp[i][j][b]|=old[b-base-1]>>(64-change);
                }
        }
        if(dp.back()[left][room/64]>>(room%64)&1)expand(a.size(),left,room);
    }
};
int main(){
    int k,q,n=0;I leaves=0,active=0,kept=0;
    while(cin>>k>>q){
        assert((k==40||k==47)&&q>=16&&q<=120);
        Recount t(q);t.k=k;t.run(cin);n++;
        leaves+=t.leaves;active+=t.active;kept+=t.moments;
    }
    cerr<<"rows "<<n<<" exact-volume completions "<<leaves<<" after label and active counts "<<active<<" after moments "<<kept<<"\n";
    assert(cin.eof()&&n==60);
}
