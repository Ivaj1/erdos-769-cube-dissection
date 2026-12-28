#include<bits/stdc++.h>
namespace M {
#define main unused
#include "moment.cpp"
#undef main
}
using namespace std;
using Z=long long;
int cube(int x){return x*x*x;}
int low(int d){
 int t=16;
 for(auto [r,u]:vector<pair<int,int>>{{3,20},{4,22},{5,30},{6,24},{7,30},{8,26},{11,30},{12,27},{16,29},{24,30}})
   if(d%r==0)t=max(t,u);
 return t;
}
int ce(int a,int b){return (a+b-1)/b;}
int Q,K,idx,hi,lo,cs[123],L[123],v[123],R,W,freeL[123],caps[123],limit[123];
int den[50],n;
struct Trip{int a,b,c;};
struct Five{uint8_t a,b,c,d,e;}; unordered_map<int,vector<Five>> quints;
unordered_map<int,vector<Trip>> triples;bool permitted[123];int oldgrid;
Z tt,events,kept,leaves,moment,cut,full,starts;
int cnt,budget;
bool done;
set<array<unsigned char,123>> inventories;
using B=__int128_t;
struct Plan{int c,n; Z a,b; int x[10],k[10];};
vector<Plan> plans[121][121];
int thresh[121][121];
void read_plans(){
   ifstream f("plans.txt");assert(f);int q,d,L,n;
   while(f>>q>>d>>L>>n){
     thresh[q][d]=L;
     while(n--){
       Plan p{}; f>>p.c>>p.a>>p.b>>p.n;
       assert(p.n<=10&&p.a<1000000000LL&&p.b<1000000000LL);
       for(int i=0;i<p.n;i++)f>>p.x[i]>>p.k[i];
       plans[q][d].push_back(p);
     }
   }
}
int root3(int x){int k=1;while(k*k*k<x)k++;return k;}
bool energy(int d,int t,int r){
   int l=thresh[Q][d];assert(l);
   if(t>l)return true;
   int P=d,num=0,vol=0;
   for(int j=0;j<r;j++){
      int x=M::s[j];if(x%d==0)continue;
      num+=M::n[j];vol+=cube(x)*M::n[j];
      P=max({P,root3(num)*x,ce(x,d)*d});
   }
   P=max(P,root3(vol));
   if(P>Q)return false;
   Z gap=1000000LL*(l-t)*P;
   bool some=false;
   for(auto &p:plans[Q][d]){
      if(p.a*max(p.c,P)>p.b*t&&l==t)continue;
      if(p.a*max(p.c,P)>p.b*l)continue;
      int z=Q;
      for(int k=0;k<p.n;k++){
        int x=p.x[k];
        z=min(z,x*(cs[x]/p.k[k]));if(!z)break;
      }
      if(!z)continue;
      if(p.a*max(p.c,P)<=p.b*t)some=true;
      Z saving=p.b*l-p.a*P;
      gap-=(Z)((B(1000000)*z*saving+p.b-1)/p.b);
      if(some&&gap<=0)return true;
   }
   return false;
}
void result(int r){
 if(r<lo||r>hi)return;
 leaves++;
 int m=0,g=Q;
 for(int a=Q-1;a>=1;--a)if(cs[a]){
    g=gcd(a,g);M::s[m]=a;M::n[m]=cs[a];m++;
 }
 assert(m==r&&m<40);
 if(g>1)return;
 for(int i=0;i<n;i++){
    int d=den[i],act=0,x=0,y=0,mx=0;
    for(int j=0;j<r;j++)if(M::s[j]%d){
       act+=M::n[j];x++;
       mx=max(mx,M::n[j]);
       if(M::n[j]>=4)y++;
    }
    if(act<caps[d]||!energy(d,act,r))return;
    if(d==2){
       if(act%2)return;
       if(act<=20&&act-x<6)return;
       if(act==22&&act-x<5)return;
       if(act<=28&&!y)return;
    }
    if(d==3){
       if(act==20&&x>2)return;
       if(act<=23&&act-x<8)return;
       if(act==24&&act-x<6)return;
       if(act<=26){
          bool t=false;for(int j=0;j<r;j++)if(M::s[j]%3&&M::n[j]>=5&&M::s[j]*2<Q&&cs[M::s[j]*2])t=true;
          if(!t)return;
       }
    }
    if(d==4&&act<=25&&act-x<8)return;
 }
 kept++;
 M::r=r;M::q=Q;
 if(M::test())return;
 moment++;
 array<unsigned char,123> a{};
 for(int i=1;i<Q;i++)a[i]=cs[i];
 a[0]=idx;
 inventories.insert(a);
}
struct Constraint {
  int d,t,p,lower,mx,known,volume,rank0;
  int bound[48]{};
  // endpoint at or below the last placed occurrence
  int start[121]{};
  int extra[121]{};
} cor[48];
int lnext[121],limc;
int up[121],ec[121];
void limits_init(){
 limc=0;
 for(int i=0;i<n;i++){
    int d=den[i];
    if(!limit[d])continue;
    auto &o=cor[limc++];o={};o.d=d;o.p=limit[d];o.t=v[d];o.lower=caps[d];
    for(int a=Q-1;a>=1;a--){
       if(a%d && cs[a]){
          o.known+=cs[a];o.volume+=cube(a)*cs[a];o.mx=max(o.mx,a);
          o.lower=max(o.lower,0);
          o.rank0=max({o.rank0,root3(o.known)*a,ce(a,d)*d});
       }
       o.start[a]=o.known;
    }
    for(int k=0;k<=o.t;k++){
       int p=min(Q,((o.p+1)*k-1)/o.t);
       o.bound[k]=p;
       if(p<o.rank0||cube(p)<o.volume)o.lower=max(o.lower,k+1);
    }
    for(int j=1;j<=W;j++){
       int x=L[j];
       o.extra[j]=x%d?o.extra[j-1]:x;
    }
 }
 for(int x=Q-1,q=0;x>=1;x--){q+=cs[x];up[x]=q;}
}
bool goodfill(int j,int left,int volume,int r){
 int x=L[j],prev=R-left;
 if(left+r<lo)return false;
 for(int ti=0;ti<limc;ti++){
    auto &o=cor[ti];int d=o.d;
    int t=v[d];if(t<o.lower)return false;
    int P=o.bound[t];
    if(cube(P)<o.volume)return false;
    int low=max({t-left,o.lower,1});
    // integral candidates cover at most (t-a) cubes, each no larger than 'z'.
    int z=o.extra[j];
    if(!z)low=t;
    int extraMax=cube(z)*(t-low);
    // active allowance at true a is bounded by floor((p+1)*a/t0).
    // the continuous cubic plus the linear integral allowance is convex
    int g=min(Q,((o.p+1)*low-1)/o.t);
    int z3=cube(z);
    if(volume+o.volume>cube(P)+extraMax)return false;
    // Separate maximum active side and volume at the two ends.
    int hiSide=min({x, P/d*d-1, P-o.mx});
    if(hiSide<1){
       if(t-left<o.lower||volume>left*z3)return false;
    }else if(volume>left*cube(hiSide)+max(0,z3-cube(hiSide))*(t-low))return false;
 }
 return true;
}
void go(int pos,int left,int volume,int r){
 if(!done||r>hi||left+r<lo||volume<left)return;
 if(++cnt>budget){done=false;return;}
 if(!left){if(!volume)result(r);return;}
 if(!pos||volume>left*cube(L[pos])||volume<left*cube(L[1])||freeL[pos]+r<lo)return;
 if(left==5){
    auto it=quints.find(volume); if(it==quints.end())return;
    for(auto [a,b,c,d,e]:it->second){
       if(a>L[pos])break;
       if(!permitted[a]||!permitted[b]||!permitted[c]||!permitted[d]||!permitted[e])continue;
       int t2=v[2]-(a%2==0)-(b%2==0)-(c%2==0)-(d%2==0)-(e%2==0);
       if(Q%2==0&&(t2<16||t2%2))continue;
       int t4=v[4]-(a%4==0)-(b%4==0)-(c%4==0)-(d%4==0)-(e%4==0);
       if(Q%4==0&&t4<22)continue;
       int add=r;
       for(int x:{a,b,c,d,e})if(cs[x]++==0)add++;
       result(add);
       for(int x:{a,b,c,d,e})cs[x]--;
    }
    return;
 }
 if(left==3){
    auto it=triples.find(volume);if(it==triples.end())return;
    for(auto [a,b,c]:it->second){
       if(a>L[pos]||!permitted[a]||!permitted[b]||!permitted[c])continue;
       int add=r;
       bool ok=true;
       for(int x:{a,b,c}){
          if(cs[x]++==0)add++;
          int num=0;for(int j=Q-1;j>=x;j--)num+=cs[j];
          if(num>cube(Q/x))ok=false;
       }
       if(ok)result(add);
       for(int x:{a,b,c})cs[x]--;
    }
    return;
 }
 while(pos&&cube(L[pos])+ (left-1)*cube(L[1])>volume)pos--;
 if(!pos)return;
 // Maximum possible count of new sizes across the remaining distinct slots.
 if(r+min(freeL[pos],left)<lo)return;
 if(!goodfill(pos,left,volume,r))return;
 // number of already reserved pieces at or above a size
 int spent=K-left;
 int knownlow=0;
 for(int a=1;a<L[pos];a++)knownlow+=cs[a];
 for(int j=pos;j>0;--j){
    int x=L[j];
    if(left*cube(x)<volume)break;
    if(j<pos)for(int a=x;a<L[j+1];a++)knownlow-=cs[a];
    if(spent-knownlow+1>cube(Q/x))continue;
    bool ok=true;
    for(int z=0;z<n;z++){
       int d=den[z];if(x%d==0&&v[d]==caps[d]){ok=false;break;}
    }
    if(!ok)continue;
    int oldmax[48],oldlower[48];
    for(int ti=0;ti<limc;ti++){
       auto&o=cor[ti];int d=o.d;
       oldmax[ti]=o.mx;oldlower[ti]=o.lower;
       if(x%d){
          o.volume+=cube(x);
          int num=o.start[x]+(R-left)-(o.t-v[d])+1;
          int p=max({ce(x,d)*d,x+o.mx,root3(num)*x});
          o.mx=max(x,o.mx);
          o.lower=max(o.lower,ce(p*o.t+1,o.p+1));
          if(v[d]<o.lower)ok=false;
       }else if(v[d]<=o.lower)ok=false;
    }
    for(int z=0;z<n;z++)if(x%den[z]==0)v[den[z]]--;
    int k=cs[x]++==0;
    if(ok)go(j,left-1,volume-cube(x),r+k);
    cs[x]--;
    for(int ti=0;ti<limc;ti++){
       auto&o=cor[ti];
       if(x%o.d)o.volume-=cube(x);
       o.mx=oldmax[ti];o.lower=oldlower[ti];
    }
    for(int z=0;z<n;z++)if(x%den[z]==0)v[den[z]]++;
    if(!done)return;
 }
}
int main(int argc,char**argv){
 read_plans();budget=atoi(argv[1]);
 int qlo=atoi(argv[2]),qhi=atoi(argv[3]),klo=atoi(argv[4]),khi=atoi(argv[5]);
 string l;int prevQ=0,prevK=0;int f=0;
 auto emit=[&](){
    if(!prevQ)return;
    cerr<<prevK<<" "<<prevQ<<" "<<starts<<" "<<cut<<" "<<events<<" "<<leaves<<" "<<kept<<" "<<moment<<" "<<inventories.size()<<" "<<(double)clock()/CLOCKS_PER_SEC<<"\n";
    for(auto&a:inventories){
       cout<<prevK<<" "<<prevQ<<" "<<int(a[0]);
       for(int i=prevQ-1;i>=1;i--)if(a[i])cout<<" "<<i<<" "<<int(a[i]);
       cout<<"\n";
    }
    inventories.clear();starts=cut=events=leaves=kept=moment=0;
 };
 ofstream pending(argv[6]);
 while(getline(cin,l)){
    ++f;
    istringstream in(l);
    int r;in>>K>>Q>>idx>>hi>>r;
    if(Q<qlo||Q>qhi||K<klo||K>khi)continue;
    assert(Q<=120);
    if(Q!=prevQ||K!=prevK){emit();prevQ=Q;prevK=K;}
    starts++;
    lo=K==40?9:10;
    int V=cube(Q);R=K;
    fill_n(cs,123,0);
    for(int j=0;j<r;j++){int x;in>>x;in>>cs[x];V-=cube(x)*cs[x];R-=cs[x];}
    n=0;
    for(int d=2;d<=Q;d++)if(Q%d==0){
       caps[d]=low(d);den[n++]=d;v[d]=K;
       for(int j=d;j<Q;j+=d)v[d]-=cs[j];
       assert(v[d]>=caps[d]);
    }
    fill_n(limit,123,0);int m;in>>m;for(int j=0;j<m;j++){int d,a;in>>d>>a;limit[d]=a;}
    in>>W;
    assert(Q<=120);
    if(oldgrid!=Q){
       quints.clear();
       const int m=min(48,Q-1);
       for(uint8_t a=1;a<=m;a++)for(uint8_t b=1;b<=a;b++)for(uint8_t c=1;c<=b;c++)
        for(uint8_t d=1;d<=c;d++)for(uint8_t e=1;e<=d;e++){
           quints[cube(a)+cube(b)+cube(c)+cube(d)+cube(e)].push_back({a,b,c,d,e});
        }

       triples.clear();
       oldgrid=Q;
       for(int a=1;a<Q;a++)for(int b=1;b<=a;b++)for(int c=1;c<=b;c++){
         int z=cube(a)+cube(b)+cube(c);triples[z].push_back({a,b,c});
       }
    }
    fill_n(permitted,123,false);
    for(int j=1;j<=W;j++){
       in>>L[j];assert(L[j]<=48);permitted[L[j]]=true;freeL[j]=freeL[j-1]+(!cs[L[j]]);
    }
    assert(in);
    cnt=0;done=true;limits_init();
    go(W,R,V,r);events+=cnt;
    if(!done){pending<<f<<" "<<l<<"\n";cut++;}
 }
 emit();
}
