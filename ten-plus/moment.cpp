// Necessary conditions from weighted lines. Binary I/O as in plus.cpp.
#include<bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error assertions required
#endif
using Z=long long;
using W=__int128_t;
template<class X> X sq(X x){return x*x;}
template<class X> X cb(X x){return x*x*x;}
constexpr int R=40;
int q,r,s[R],n[R];
long long hits[32]{};
int test(){
 for(int d=2;d<=q;d++)if(q%d==0){
    // The nonintegral support in units of d.
    int u=0,t=0,maxrep=0,idx[R],a=0;
    Z V=0,B=0;
    int weights[R];
    for(int j=0;j<r;j++)if(s[j]%d){
       idx[u++]=j;t+=n[j];
       maxrep=max(maxrep,n[j]);
       V+=cb((Z)s[j])*n[j];B+=sq((Z)s[j])*n[j];
       a=max(a,(s[j]+d-1)/d*d);
    }
    if(t==0) continue;
    if(t<8)return 1;
    if(t<=12&&d!=2)return 2;
    if(t==8&&maxrep!=8)return 2;
    if(t<=11&&t!=8)return 3;
    if(t<=15&&d==2&&t%2)return 4;
    if(t<16&&d==2&&maxrep<4)return 5;
    if(t<16&&d==2&&t==14&&maxrep<7){
       // Per axis at least one extreme consists of four equal squares.
       // Repeated size at two perpendicular extremes requires six copies.
       if(maxrep<6){
          int count=0;for(int i=0;i<u;i++)count+=n[idx[i]]>=4;
          if(count<3)return 6;
       }
    }
    int h=s[idx[0]];
    // Each complete line contains an active tile if the complementary
    // stock cannot sum to q. Use an explicit large-side sufficient case.
    bool all=(u==r);
    if(2*V<2*cb((Z)d))return 7;
    if(B<4LL*h*h)return 8;
    // Positive modular weights, units normalized by d.
    for(int k=1;k<d;k++)if(gcd(k,d)==1){
       Z S=0,C=0;
       for(int l=0;l<u;l++){
          int j=idx[l],w=weights[j]=k*s[j]%d;
          S+=sq((Z)w)*s[j]*n[j];C+=sq((Z)s[j])*w*n[j];
       }
       if(S<sq((Z)d)*a || cb((W)S)<cb(sq((W)d))*V)return 9;
       if(all&&C<sq((Z)q)*d)return 10;
       if(cb((W)C)<cb((W)d)*sq((W)V))return 13;
       if(C<sq((Z)d)*a)return 14;
       Z p=0,b=0,L=0,E=0;
       for(int l=0;l<u;l++){
          int j=idx[l];
          const Z x=s[j],w=weights[j];
          Z caps=C-b+x*x*p-x*x*w;
          if(caps<3*x*x*(d-w))return 11;
          Z two=S-L+x*E-x*w*w;
          if(2*two<3*x*(Z(d)*d-w*w))return 12;
          b+=x*x*w*n[j];p+=w*n[j];L+=x*w*w*n[j];E+=w*w*n[j];
       }
    }
 }
 return 0;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 assert(argc==2);r=atoi(argv[1]);assert(r<=R);
 uint16_t row[1+2*R];int m=(1+2*r)*2,tot=0;
 while(cin.read((char*)row,m)){
    q=row[0];assert(q<=1024);
    for(int i=0;i<r;i++){s[i]=row[1+2*i];n[i]=row[2+2*i];}
    int u=test();hits[u]++;tot++;
    if(!u)cout.write((char*)row,m);
 }
 assert(cin.eof()&&!cin.gcount());
 cerr<<tot<<" "<<hits[0]<<" t="<<double(clock())/CLOCKS_PER_SEC;
 for(int i=1;i<16;i++)cerr<<" "<<hits[i];cerr<<"\n";
 return 0;
}
