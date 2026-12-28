#include<bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using U=uint64_t;
const int R=24;
using V=array<int,R>;
int q,k,s[R],nr;
struct Template{ V fix,cen,pin[13];};
Template temp[501];
long long ns=0,planes=0,cuts=0,hot=0,bt=0,limit=600,budget=100;
struct H{
 size_t operator()(const V&v)const{
   U z=0;for(int i=0;i<R;i++)z=(z^v[i])*0x9e3779b185ebca87ULL;
   return z;
 }
};
unordered_map<V,bool,H> good;
struct Filter{
 int Q,g,x[R],a[R],j[R],h[13],tau[13],t0,fail,nodes;
 V n,pin[13],cen;
 // event counts indexed by end position
 V event[2000]{};
 int y[2000]{};
 bool possible(V&v,int cnt,int &fuel){
    if(!cnt)return true;
    if(--fuel<0)return true;
    int left=0,right=Q+1,top=Q;
    U avail=1;
    if(Q<=63)for(int i=0;i<R;i++)if(v[i]){
       int n=v[i];for(int t=1;n;t*=2){int b=min(t,n);if(b*x[i]<64)avail|=avail<<(b*x[i]);n-=b;}
    }
    for(int m=0;m<Q;){
       int z=m,ht=y[m++];while(m<Q&&y[m]==ht)++m;
       if(ht==Q)continue;
       if(Q<=63&&!(avail>>(Q-ht)&1))return false;
       if((z==0||y[z-1]>ht)&&(m==Q||y[m]>ht)){
          if(Q<=63&&!(avail>>(m-z)&1))return false;
          if(m-z<right-left)left=z,right=m,top=ht;
       }
    }
    assert(top<Q);
    for(int b=0;b<R;b++)if(v[b]&&x[b]<=min(right-left,Q-top)){
      --v[b];fill(y+left,y+left+x[b],top+x[b]);
      bool hit=possible(v,cnt-1,fuel);
      ++v[b];fill(y+left,y+left+x[b],top);if(hit)return true;
    }
    return false;
 }
 bool lines(V v,int Q,int D=2){
   V z{}; V need[R]; int high[R]{}; U vals[R]{};
   for(int i=0;i<R;i++)need[i].fill(60);
   int used=0;
   auto rows=[&](auto&&self,int j,int left)->void{
      if(!left){
         for(int i=j;i<R;i++)z[i]=0;
         if(normal){bool ok=false;for(int i=0;i<R;i++)if(z[i]&&(mask>>i&1))ok=true;if(!ok)return;}
         for(int i=0;i<R;i++){
           vals[i]|=1ULL<<z[i];
           if(z[i]){
              high[i]=max(high[i],z[i]);
              for(int a=0;a<R;a++)need[i][a]=min(need[i][a],z[a]);
           }
         }
         used++;return;
      }
      while(j<R&&(!v[j]||x[j]>left)){z[j]=0;j++;}
      if(j==R)return;
      int mx=min(v[j],left/x[j]);
      for(int r=0;r<=mx;r++){z[j]=r;self(self,j+1,left-r*x[j]);}
   };
   // handle skipped indices by clearing at return
   rows(rows,0,Q);
   if(!used)return false;
   for(int i=0;i<R;i++)if(v[i]){
      if(!high[i])return false;
      if(D==3){
        if(v[i]*x[i]*x[i]>high[i]*Q*Q)return false;
        for(int a=0;a<R;a++){
          int b=min(x[i],x[a]);
          if(3*x[i]*x[i]*(need[i][a]-(a==i))>b*b*(v[a]-(a==i)))return false;
        }
        continue;
      }
      if(v[i]*x[i]>high[i]*Q)return false;
      for(int k=0;k<R;k++)if(need[i][k]&&2*x[i]*(need[i][k]-(i==k))>min(x[i],x[k])*(v[k]-(i==k)))return false;
      int b=Q/x[i];U can=1;
      for(int j=1;j<=b+(Q%x[i]!=0);j++){
          U nxt=0;for(U opt=vals[i];opt;opt&=opt-1)nxt|=can<<__builtin_ctzll(opt);
          if(j>=b&&!(nxt>>v[i]&1))return false;
          if(nxt==can){if(!(nxt>>v[i]&1))return false;break;}
          can=nxt;
      }
   }
   return true;
 }
 bool planar(V live,const V&fixed){
    V key{};int r=0,cnt=0;
    for(int i=0;i<R;i++)if((live[i]+=fixed[i]))key[r++]=x[i]*64+live[i],cnt+=live[i];
    auto it=good.find(key);if(it!=good.end())return it->second;
    planes++;
    int fuel=budget;
    int old=Q;normal=true;
    for(int i=0;i<R;i++)if(live[i]==3&&2*x[i]==Q){Q/=2;live[i]=0;cnt-=3;normal=false;break;}
    bool b=lines(live,Q)&&possible(live,cnt,fuel);
    Q=old;
    if(fuel<0)bt++;
    if(good.size()>700000)good.clear();
    good.emplace(key,b);return b;
 }
 static constexpr int bits=15;
 struct Entry{
   uint32_t mark;
   uint16_t len;
   array<uint16_t,72> data;
 };
 Entry *memo=new Entry[1<<bits]{};
 uint32_t mark=0;
 bool repeated(int t,V left,bool central){
    if(!mark)abort();
    uint64_t h=0;
    array<uint16_t,72> key;
    int len=0;
    auto push=[&](int n){assert(len<int(key.size()) && 0<=n && n<=65535);key[len++]=n;h=(h^n)*0x9e3779b185ebca87ULL;};
    push(2*t+central);for(int i=0;i<R;i++)push(left[i]);
    // Tiles ending exactly at Q are live too. Retain their labels.
    for(int b=t+1;b<=Q;b++)if(event[b]!=V{})for(int u=0;u<R;u++)
       for(int j=0;j<event[b][u];j++)push(b*R+u);
    assert(len<=72);
    auto& e=memo[h>>(64-bits)];
    if(e.mark==mark&&e.len==len&&!memcmp(e.data.data(),key.data(),len*2))return true;
    e.mark=mark;e.len=len;memcpy(e.data.data(),key.data(),len*2);
    return false;
 }
 int mask;
 bool normal;
 bool step(int t,V left,V live,int na,int nex,bool central){
    if(t==Q)return central&&left==V{};
    if(++nodes>limit){hot++;return true;}
    for(int i=0;i<R;i++)live[i]-=event[t][i];
    int sec=t/g,rem=h[sec];
    for(int i=0;i<R;i++)rem-=live[i]*a[i];
    if(rem<0)return false;
    if(!central){
       if(t>=ce)return false;
       for(int i=0;i<R;i++)if(live[i]+left[i]<cen[i] )return false;
    }
    // Independent repeat test disabled for the terminal control.
    if(t==nex){
       nex=Q;
       for(int b=t+1;b<Q;b++)if(event[b]!=V{}){nex=b;break;}
    }
    // fill current layer
    int suf[R+1]{},dv[R+1]{};
    for(int i=R-1;i>=0;i--){
       int z=t+x[i]<=Q?left[i]:0;
       suf[i]=suf[i+1]+a[i]*z;dv[i]=z?gcd(dv[i+1],a[i]):dv[i+1];
    }
    auto put=[&](auto&&self,int i,int d,int next)->bool{
       if(!d){
          bool mid=central||(t>=t0&&t<ce&&live==cen);
          next=min(next,tau[sec]);
          if(!mid&&next>=ce)return false;
          if(!planar(live,pin[sec]))return false;
          return step(next,left,live,0,next,mid);
       }
       if(d>suf[i]||d%dv[i])return false;
       int l=max(0,(d-suf[i+1]+a[i]-1)/a[i]),b=t+x[i];
       int u=b>Q?0:min(left[i],d/a[i]);
       for(int m=l;m<=u;m++){
           if(m)live[i]+=m,left[i]-=m,event[b][i]+=m;
           bool ok=self(self,i+1,d-m*a[i],m?min(b,next):next);
           if(m)live[i]-=m,left[i]+=m,event[b][i]-=m;
           if(ok)return true;
       }
       return false;
    };
    return put(put,0,rem,nex);
 }
 bool test(){
    g=Q/q;assert(g*q==Q&&Q<2000);
    for(int i=0;i<R;i++)a[i]=x[i]*x[i];
    mask=0;for(int b=0;b<k;b++){
       int i=0;while(i<R&&x[i]!=g*s[b])i++;
       assert(i<R);j[b]=i;mask|=1<<i;
    }
    normal=true;if(!lines(n,Q,3))return false;
    for(int p=0;p<nr;p++){
       auto&T=temp[p];V left=n;cen={};
       bool ok=true;
       for(int i=0;i<k;i++){
          int z=j[i];left[z]-=T.fix[i];cen[z]=T.cen[i];if(left[z]<cen[z])ok=false;
       }
       if(!ok)continue;
       for(int u=q-1;u>=0;u--){
          pin[u]={};h[u]=Q*Q;
          for(int i=0;i<k;i++)pin[u][j[i]]=T.pin[u][i],h[u]-=a[j[i]]*T.pin[u][i];
          tau[u]=(u+1==q||T.pin[u]!=T.pin[u+1])?g*(u+1):tau[u+1];
       }
       nodes=0;
       // keep section index boundaries until the central layer has occurred
       for(t0=0;t0<Q;t0+=g){
          int idx=t0/g;
          int z=0;for(int i=0;i<R;i++)z+=a[i]*cen[i];
          if(z!=h[idx])continue;
          if(idx&&pin[idx]==pin[idx-1])continue;
          int end=tau[idx];
          int sv=g;
          // search for centre at any point of constant run [t0,end)
          ce=end;
          mark++;ns++;
          bool mirror=t0>Q-ce;
          int saved=t0;
          if(mirror){
              t0=Q-ce;ce=Q-saved;
              reverse(pin,pin+q);reverse(h,h+q);
              for(int u=q-1;u>=0;u--)tau[u]=(u+1==q||pin[u]!=pin[u+1])?g*(u+1):tau[u+1];
          }
          if(step(0,left,V{},0,0,false)){cuts+=nodes;return true;}
          if(mirror){
              t0=saved;
              reverse(pin,pin+q);reverse(h,h+q);
              for(int u=q-1;u>=0;u--)tau[u]=(u+1==q||pin[u]!=pin[u+1])?g*(u+1):tau[u+1];
          }
       }
       cuts+=nodes;
    }
    return false;
 }
 int ce;
};
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 limit=atoi(argv[1]);budget=atoi(argv[2]);
 int total=0,kept=0,oldq=0,prev=0;
 Filter F{};
 string line;
 while(getline(cin,line)){
    istringstream ss(line);int K,index;ss>>K>>F.Q>>index;
    if(index!=prev){
       ifstream in("rule"+to_string(index)+".txt");assert(in.good());
       in>>q>>k;for(int i=0;i<k;i++)in>>s[i];in>>nr;assert(nr>0&&nr<500&&q<=12);
       for(int a=0;a<nr;a++){
          for(int i=0;i<k;i++)in>>temp[a].fix[i];
          for(int i=0;i<k;i++)in>>temp[a].cen[i];
          for(int u=0;u<q;u++)for(int i=0;i<k;i++)in>>temp[a].pin[u][i];
          assert(in.good());
       }
       prev=index;good.clear();
    }
    if(F.Q!=oldq)good.clear(),oldq=F.Q;
    int tot=0,V=0,r=0,x,y;
    while(ss>>x>>y){
       assert(x>0&&x<F.Q&&y>0&&(!r||x<F.x[r-1])&&r<R);
       F.x[r]=x;F.n[r]=y;r++;tot+=y;V+=x*x*x*y;
    }
    for(int j=r;j<R;j++){F.x[j]=F.Q+1;F.n[j]=0;}
    assert(tot==K&&V==F.Q*F.Q*F.Q);
    if(F.test()){cout<<line<<"\n";kept++;}
    if(++total%20000==0)cerr<<total<<" "<<F.Q<<" "<<index<<" "<<kept<<" "<<hot<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 }
 cerr<<total<<" "<<kept<<" tests "<<ns<<" nodes "<<cuts<<" memo "<<planes<<" hot "<<hot<<" "<<bt<<" t="<<double(clock())/CLOCKS_PER_SEC<<"\n";
 return 0;
}
