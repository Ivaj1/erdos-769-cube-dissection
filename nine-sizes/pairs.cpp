// Endpoint orders for a hypothetical section before choosing a scale.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error assertions required
#endif
using U=uint64_t;
struct Order {
  int a[10]{},b[10]{},w[11]{},n=0;
};
struct Probe {
    int f,m,all,r[10],budget,H,requested;
    int visits=0,count=0;
    bool timed=false;
    vector<int> rows;
    U edge[1024]{};
    int reach[1024]{};
    bool coherent(const Order& X,const Order& Y){
        int z[14];fill_n(z,14,-1);
        for(int j=1;j<=Y.n;j++){
           int row=Y.w[j];
           for(int k=row;k;k&=k-1){
              int i=__builtin_ctz(k);int a=0;
              for(int t=row;t;t&=t-1){
                 int h=__builtin_ctz(t);if(X.a[h]<X.a[i])a+=r[h];
              }
              a%=f;
              int b=(a+r[i])%f;
              if(z[X.a[i]]>=0&&z[X.a[i]]!=a)return false;
              if(z[X.b[i]]>=0&&z[X.b[i]]!=b)return false;
              z[X.a[i]]=a;z[X.b[i]]=b;
           }
        }
        return true;
    }
    using Z=long long;
    // Durations of the nonempty strips in each order are strictly positive.
    bool equations(const Order& X,const Order& Y){
        Z a[10][20]{},d[20]{};
        int n=0,startY=0;
        for(auto *W:{&X,&Y}){
            if(W==&Y)startY=n;
            for(int j=1;j<=W->n;j++)if(W->w[j]){
                for(int i=0;i<m;i++)if(W->w[j]>>i&1)
                    a[i][n]=(W==&X?1:-1);
                n++;
            }
        }
        assert(n<=18);
        Z A[10][20];memcpy(A,a,sizeof a);
        int pivot[20],rank=0,free=-1;
        for(int k=0;k<n;k++){
           int i=rank;while(i<m&&!a[i][k])i++;
           if(i==m){pivot[k]=-1;free=k;continue;}
           swap(a[i],a[rank]);
           if(a[rank][k]<0)for(int j=0;j<n;j++)a[rank][j]*=-1;
           for(int h=0;h<m;h++)if(h!=rank&&a[h][k]){
              Z x=a[rank][k],y=a[h][k],g=0;
              for(int j=0;j<n;j++){
                 Z z=a[h][j]=x*a[h][j]-y*a[rank][j];g=gcd(g,z);
              }
              if(g)for(int j=0;j<n;j++){a[h][j]/=g;assert(abs(a[h][j])<10000000);}
           }
           pivot[k]=rank++;
        }
        for(int i=0;i<rank;i++){
            if(*min_element(a[i],a[i]+n)>=0)return false;
        }
        {
           Z L=1;
           for(int k=0;k<n;k++)if(pivot[k]>=0){
               L=lcm(L,a[pivot[k]][k]);assert(L<10000000);
           }
           set<array<Z,20>> labels;
           for(int i=0;i<m;i++){
              array<Z,20> v{};
              for(int j=0;j<n;j++)if(pivot[j]<0){
                 Z y=L*A[i][j]*(j<startY);
                 for(int k=0;k<startY;k++)if(pivot[k]>=0)y-=A[i][k]*a[pivot[k]][j]*(L/a[pivot[k]][k]);
                 v[j]=y;
              }
              labels.insert(v);
           }
           if((int)labels.size()<requested)return false;
        }
        if(rank+1==n){
           assert(free>=0);Z g=1;
           for(int k=0;k<n;k++)if(pivot[k]>=0){
              g=lcm(g,a[pivot[k]][k]);assert(g<10000000);
           }
           Z P=0,R=0;
           for(int k=0;k<n;k++){
              d[k]=(k==free?g:-a[pivot[k]][free]*(g/a[pivot[k]][k]));
              assert(d[k]>0&&d[k]<10000000);
              (k<startY?P:R)+=d[k];
           }
           Z common=0;for(int k=0;k<n;k++)common=gcd(common,d[k]);
           P=max(P,R)/common;
           Z s[10]{},cost=0;
           for(int i=0;i<m;i++){
              for(int j=0;j<startY;j++)s[i]+=A[i][j]*d[j]/common;
              assert(s[i]>0);
              cost+=100000LL*P/s[i];
           }
           if(cost>3000000)return false;
           bool pass=false;
           for(int c=0;c<f;c++){
              bool ok=true;
              for(int i=0;i<m;i++)if(s[i]*c%f!=r[i])ok=false;
              if(ok)pass=true;
           }
           if(!pass)return false;
        }
        return true;
    }
    bool valid(const Order& X,const Order& Y){
       if(!coherent(X,Y)||!coherent(Y,X))return false;
       int lt[10]{};
       for(auto *A:{&X,&Y})for(int i=0;i<m;i++)for(int j=0;j<m;j++){
           if(A->a[i]<=A->a[j]&&A->b[i]>=A->b[j]){
              if(A->a[i]==A->a[j]&&A->b[i]==A->b[j]){
                  if(r[i]!=r[j])return false;
              }else lt[i]|=1<<j;
           }
       }
       // Strict containment forces strict length increase.
       for(int k=0;k<m;k++)for(int i=0;i<m;i++)if(lt[i]>>k&1)lt[i]|=lt[k];
       for(int i=0;i<m;i++)if(lt[i]>>i&1)return false;
       return equations(X,Y);
    }
    bool search(Order W,int live,int used,U pairs,const vector<int>&allow,const Order *fixed){
       if(++visits>budget)return timed=true;
       if(!live&&used==all){
          if(fixed){
              if(valid(*fixed,W)){
                 count++;
                 for(auto v:{*fixed,W}){
                    cout<<v.n;
                    for(int k=1;k<=v.n;k++)cout<<" "<<v.w[k];
                    cout<<" ";
                 }
                 cout<<m<<" "<<f<<"\n";
              }
              return false;
          }
          vector<int> ok{0};int sel=0;
          for(auto x:rows)if(x&&!(pairs&edge[x])){
              Order tmp{};tmp.n=1;tmp.w[1]=x;
              if(coherent(W,tmp)){ok.push_back(x);sel|=x;}
          }
          if(sel!=all)return false;
          return search(Order{},0,0,0,ok,&W);
       }
       if(W.n==m)return false;   // each event changes two or more intervals
       int prior=used^live;
       for(int w:allow)if(w!=live&&!(w&prior)){
          if((w|used)!=all && W.n+1>=m)continue;
          Order t=W;t.n++;t.w[t.n]=w;
          bool skip=false;
          for(int y=w^live;y;y&=y-1){
             int i=__builtin_ctz(y);
             if(w>>i&1)t.a[i]=t.n;
             else t.b[i]=t.n;
          }
          if(!fixed){
             // Index equal residues by increasing (start,end) in X.
             for(int i=0;i<m;i++)if(r[i]==(i?r[i-1]:-1)){
                if(t.a[i]&&!t.a[i-1])skip=true;
                if(t.a[i]==t.a[i-1]&&t.b[i]&&!t.b[i-1])skip=true;
             }
          }
          if(skip||(fixed&&!coherent(*fixed,t)))continue;
          int hit=0,nd=0;
          for(int u=1;u<=t.n;u++){
             int end=t.w[u-1]&~t.w[u];
             if(end&~hit){
                if(++nd>H){skip=true;break;}
                hit|=t.w[u-1];
                if(__builtin_popcount(hit)+(H-nd)*H<m){skip=true;break;}
             }
          }
          if(skip)continue;
          U p=pairs|edge[w];
          if(!fixed){
             int seen=0;for(int v:rows)if(!(p&edge[v]))seen|=v;
             if(seen!=all)continue;
          }
          if(search(t,w,used|w,p,allow,fixed))return true;
       }
       return false;
    }
    bool run(int h){
       H=h;all=(1<<m)-1;
       sort(r,r+m);rows.clear();
       for(int x=0;x<=all;x++){
          int v=0;U z=0;
          for(int i=0;i<m;i++)if(x>>i&1){
             v+=r[i];
             for(int j=0;j<i;j++)if(x>>j&1)z|=1ULL<<(i*(i-1)/2+j);
          }
          edge[x]=z;
          if(!(v%f)&&__builtin_popcount(x)<=h)rows.push_back(x);
       }
       return search(Order{},0,0,0,rows,nullptr);
    }
};
int main(int argc,char **argv){
   int lo=atoi(argv[1]),hi=atoi(argv[2]),limit=atoi(argv[3]),minF=atoi(argv[4]);
   int m,f,n=0,kept=0,cuts=0;
   while(cin>>m>>f){
      Probe x{};x.m=m;x.f=f;
      for(int i=0;i<m;i++)cin>>x.r[i];
      if(m<lo||m>hi||f<minF)continue;
      x.budget=limit;x.requested=atoi(argv[6]);n++;
      if(x.run(atoi(argv[5]))){
         kept++;cuts+=x.timed;
         cout<<m<<" "<<f<<" "<<x.timed<<" "<<x.visits;
         for(int i=0;i<m;i++)cout<<" "<<x.r[i];cout<<"\n";
      }
      cerr<<m<<" "<<f<<" "<<x.count<<" "<<x.visits<<" "<<x.timed<<" ";cerr<<n<<" "<<kept<<" "<<cuts<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
   }
   cerr<<n<<" "<<kept<<" "<<cuts<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
