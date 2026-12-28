// Independent route to the last half-count blocks. Generate complete chains
// of nonintegral witnesses, then only the as yet unspecified side labels.
#include "splitlib.inc"
struct Spec { int c,f,energy;vector<int> y; };
vector<Spec> small,T8;
vector<Spec> readSpecs(string path){
 ifstream in(path);string l;assert(in);vector<Spec> out;
 while(getline(in,l)){
    int mask,v;Spec z;istringstream ss(l);
    ss>>mask>>z.c>>z.f>>z.energy;
    while(ss>>v)z.y.push_back(v);
    out.push_back(z);
 }
 return out;
}
int Q,stock[1200],K0,HMAX,idx0,mask0;
bool initlabel[600];
long long chains,subsets,done;
Volume engine;
Anchor A;
int last3,last2;
bool packed(int s[],int r){
 int k=0;for(int i=r-1;i>=0;--i)if((k+=stock[s[i]])>cube(Q/s[i]))return false;
 return true;
}
using Key=array<unsigned short,14>;
set<Key> keep;
void seed(int q,int t,int j,Z V){
 if(t<9-j||V<0||j>9)return;
 if(q==Q){
    Key key{};int pos=0;
    for(int a=1;a<=HMAX;a++)if(!initlabel[a]&&stock[a]){
       key[pos++]=a;key[pos++]=stock[a];
    }
    keep.insert(key);chains++;
    return;
 }
 int b=q-int(A.base.back())*(q/Q0),d=Q/q;
 if(t<8 || (t<16 && (d!=2||Q>256)) || (d==3&&t<20))return;
 // Lower bounds on the final two prime cohorts computed before recursion.
 auto test=[&](int f, const vector<int>&u,int mul=1){
    if(d%f||u.size()>t)return;
    int e=d/f,sz=j,n=t-u.size();Z w=V;
    if(e>1&&(n<8||(n<16&&(e!=2||Q>256))||(e==3&&n<20)))return;
    if(u[0]*mul*e>HMAX)return;
    for(int a:u){
       int y=a*mul*e;
       assert(y%d);
       sz+=!stock[y]++;w-=cube(Z(y));
    }
    if(sz<=9&&w>=0)seed(q*f,n,sz,w);
    for(int a:u)stock[a*mul*e]--;
 };
 int lim=b<=3?37:b<=5?35:b==6?33:b<=10?32:0;
 if(t<=lim){
    for(auto&v:small)if(v.c<=b&&v.energy<=10000*t)test(v.f,v.y);
 }else{
    assert(t<=30);
    auto add=[&](int f,int minT,vector<int> u){
       if(d%f||t<minT)return;
       for(int g=1;g<=b;g++)if(gcd(f,g)==1)test(f,u,g);
    };
    add(2,8,{1,1,1,1});
    add(3,17,{2,1,1,1,1,1});
    add(4,22,{2,2,2,1,1,1,1});
    add(4,30,{3,1,1,1,1,1,1,1});
    add(5,30,{3,2,2,2,1,1,1,1});
    add(3,27,{1,1,1,1,1,1,1,1,1});
    if(t>=29){
       assert(b<=(t==29?15:12));
       for(auto&v:T8)if(v.c<=b&&v.energy<=10000*t)test(v.f,v.y);
    }
 }
}
Sizes S(10),N(10);
void complete(int w[],int r,int lo,int rem,Z V,int o2,int o3){
 if(V<0 || rem<0 || (Q%3==0&&o3+rem+(9-r)<20))return;
 if(Q%2==0&&(o2+rem+(9-r)<8 || (o2+rem+(9-r)<16&&(Q>256||o2>8))))return;
 if(r<9){
    int n=9-r;
    for(int s=lo;s<=HMAX;s++)if(!stock[s]){
       if(n*cube(Z(s))>V)break;
       stock[s]=1;w[r]=s;
       complete(w,r+1,s+1,rem,V-cube(Z(s)),o2+s%2,o3+(s%3!=0));stock[s]=0;
    }
    return;
 }
 subsets++;
 int v[9];copy_n(w,9,v);sort(v,v+9);
 if(!packed(v,9))return;
 if(Q%2==0&&o2+rem<16){
    int y=0;
    for(int a:v)if(a%2){
       if(y)return;
       y=a;
    }
    if(stock[2*y])return;
 }
 if(Q%3==0&&o3+rem<27){
    // A six-square section of residue denominator three.
    bool ok=false;
    for(int a:v)if(a%3&&stock[2*a]&&stock[a]+rem>=5)ok=true;
    if(!ok)return;
 }
 S[0]=Q;
 for(int i=1;i<=9;i++){S[i]=v[9-i];N[i]=stock[S[i]];}
 done++;
 engine.solve(S,N,A);
}
int main(int argc,char**argv){
 assert(argc==4);
 target=9;int idx=atoi(argv[1]),want=atoi(argv[2]),part=atoi(argv[3]);
 auto seedmap=loadAnchors();
 auto B=next(seedmap.begin(),idx-1)->second;
 A.base=B.base;halves=6;
 readExtra(idx,A);buildDen();
 small=readSpecs("exact.txt");T8=readSpecs("best8.txt");
 ifstream f("integrated.txt");assert(f);int u;
 while(f>>Q>>u){
   if(u<9||Q<16||!finalok[Q]||Q%Q0)continue;
   if(part&&part!=Q)continue;
   assert(Q<=512);
   HMAX=Q-int(A.base[1])*Q/Q0;
   for(auto&req:B.list){
      if(req[1]>6&&Q0==2*B.base[1])continue;
      if(want&&req[1]!=want)continue;
      bool skip=false;
      for(auto&z:B.list)if(z!=req){
          bool better=true;
          for(int i=1;i<z.size();i++)if(z[i]>req[i])better=false;
          if(better)skip=true;
      }
      if(skip)continue;
      A.list={req};A.lower=K0=accumulate(req.begin()+1,req.end(),0);
      if(2*A.base[1]==Q0&&want)halves=want;
      chains=subsets=done=0;keep.clear();fill_n(stock,1200,0);fill_n(initlabel,600,false);
      Z V=cube(Z(Q));int w[9]={},r0=0,x=0,y=0;
      for(int i=1;i<req.size();i++){
         int p=A.base[i]*Q/Q0;
         w[r0++]=p;initlabel[p]=true;
         stock[p]=req[i];V-=req[i]*cube(Z(p));
         if(p%2)x+=req[i];
         if(p%3)y+=req[i];
      }
      seed(Q0,47-K0,r0,V);
      cerr<<"grid "<<Q<<" K "<<K0<<" paths "<<chains<<" unique seeds "<<keep.size()<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<"\n";
      int check=0;
      for(auto z:keep){
         int r=r0,a=x,b=y,l=47-K0;Z v=V;
         for(int i=0;i<14&&z[i];i+=2){
            int s=z[i],n=z[i+1];w[r++]=s;stock[s]=n;l-=n;v-=n*cube(Z(s));
            if(s%2)a+=n;if(s%3)b+=n;
         }
         complete(w,r,1,l-(9-r),v,a,b);
         for(int i=r0;i<r;i++)stock[w[i]]=0;
         if(++check%50000==0)cerr<<"prefix "<<check<<" "<<done<<" "<<profiles.size()<<" t="<<double(clock())/CLOCKS_PER_SEC<<"\n";
      }
      cerr<<"grid "<<Q<<" subsets "<<subsets<<" direct "<<done<<" cumulative "<<profiles.size()<<" t="<<double(clock())/CLOCKS_PER_SEC<<"\n";
   }
 }
 cerr<<"end "<<idx<<" checked "<<examined<<" positive "<<positive<<" trials "<<trials<<" unique "<<profiles.size()<<" t="<<double(clock())/CLOCKS_PER_SEC<<"\n";
 for(auto&p:profiles)cout.write((char*)p.data(),38);
 return 0;
}
