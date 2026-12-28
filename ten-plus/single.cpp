#include<bits/stdc++.h>
using namespace std;
using I=long long;
constexpr I S=100000;
struct Rec{
 int q,h,n,C=72; I W[600];
 int endat[600]{};
 int sides[32],height[32];
 bool big;
 I tries=0;
 set<vector<int>> found;
 bool budget=true;
 // event sum out at level x, still choosing sizes nondecreasing
 void go(int level,int x,int left,int mn,int remA,I remC,int top){
   if(!budget)return;
   if(++tries>800000000){budget=false;return;}
   if(remA<0||remC<0||(!big&&(x>h/2||remA<h*h||remC<2*S)))return;
   if(!left){
       if(!remA){
          if(!big)return;
          vector<int> v(sides,sides+n);
          sort(v.begin(),v.end(),greater<int>());found.insert(v);return;
       }
       x=top;if(x>=q||level>=9)return;
       left=endat[x];assert(left>0);

       // lower bounds for current and pending events
       int need=0,edges=0; I low=0;
       for(int j=x;j<q;j++)if(endat[j]){
          int L=min(q-j,h),e=(endat[j]+L-1)/L;
          need++;edges+=e;low+=W[L]*e;
       }
       if(level+need>9||n+edges>16||low>remC)return;
       if(!big){ // the half must begin by the midpoint of the first half
           int sum=0,avail=0;
           for(int j=x;j<=h/2;j++)if(endat[j]){
              sum+=endat[j];
              // if incoming is less than h, extensions from previous live ends
              if(sum>=h && (endat[j]>=h||j-x>0))avail++;
           }
           if(!avail)return;
       }
       int v=edges-int(!big);
       I c=(remC+115-(!big)*2*S)/100;
       int ar=remA-h*h*int(!big);
       if(c<0||c*c*ar<I(v)*v*v*q*q*1000000)return;
       top=x+1;while(top<q&&!endat[top])top++;
       go(level+1,x,left,1,remA,remC,top);return;
   }
   int lim=min({left,h-int(big),q-x});
   if(lim<mn||remA<mn*left)return;
   // lower bound for more occurrences
   int need=(left+lim-1)/lim;
   if(need+n>16||left*remC+16*left<I(need)*need*q*S)return;
   for(int s=mn;s<=lim;s++){
       if(s!=left&&2*s>left){if(left>lim)break;s=left;}
       if(W[s]>remC)continue;
       if(!big&&s!=h&&x==0&&s>h/2&&left>h&&left-s<h)continue;

       if(s==h)big=true;
       endat[x+s]+=s;
       sides[n++]=s;
       go(level,x,left-s,s,remA-s*s,remC-W[s],min(top,x+s));
       n--;
       endat[x+s]-=s;
       if(s==h)big=false;
   }
 }
 void run(int Q){
   q=Q;h=Q/2;big=false;n=0;
   for(int s=1;s<=h;s++)W[s]=S*q/s;
   go(1,0,q,1,q*q,S*C,q);
   cerr<<q<<" "<<tries<<" "<<budget<<" "<<found.size()<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
   assert(budget);for(auto&v:found){cout<<q;for(int s:v)cout<<" "<<s;cout<<"\n";}
 }
};
int main(){
#ifdef NDEBUG
#error assertions required
#endif
 int q;while(cin>>q){Rec r;r.run(q);}
}
