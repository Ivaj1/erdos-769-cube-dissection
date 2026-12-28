// Direct versions of the necessary projection inequalities on a final grid.
// No divisibility screen from the generator is included here.
#pragma once
#include <bits/stdc++.h>
using namespace std;
using I=long long;
using Big=__int128;
static inline I sqr(I x){return x*x;}
static inline I vol(I x){return x*x*x;}
static inline Big cube128(Big x){return x*x*x;}
struct Divisors{
    int q; vector<int> divs,units[513];
    Divisors(int Q):q(Q){
        assert(q>=1&&q<=512);
        for(int d=2;d<=q;d++)if(q%d==0){
            divs.push_back(d);
            for(int k=1;k<d;++k)if(gcd(k,d)==1)units[d].push_back(k);
        }
    }
    bool passes(int r,const int *s,const int*n)const{
        for(int d:divs){
            int idx[48],z=0,m=0;I V=0,B=0;
            for(int j=0;j<r;j++)if(s[j]%d){
                idx[z++]=j;m+=n[j];V+=n[j]*vol(s[j]);B+=n[j]*sqr(s[j]);
            }
            if(m<8|| (m<12&&m!=8) || (m<=12&&d!=2))return false;
            if(m==8&&z!=1)return false;
            if(d==2&&m<16){
                if(m%2)return false;
                int mx=0,c4=0;
                for(int i=0;i<z;i++){int a=n[idx[i]];mx=max(mx,a);c4+=(a>=4);}
                if(mx<4||(m==14&&mx<6&&c4<3))return false;
            }
            int a=0;
            for(int i=0;i<z;i++)a=max(a,s[idx[i]]);
            if(B<4*sqr(a)||V<vol(d))return false;
            int h=a+d-a%d;
            for(int u:units[d]){
                I F=0,G=0,w[48];
                for(int i=0;i<z;i++){
                    int j=idx[i];w[j]=(u*s[j])%d;
                    F+=n[j]*s[j]*sqr(w[j]);G+=n[j]*sqr(s[j])*w[j];
                }
                if(F<sqr(d)*h||cube128(F)<cube128(sqr(d))*V)return false;
                if(G<sqr(d)*h||cube128(G)<cube128(d)*V*V)return false;
                if(m==47&&G<sqr(q)*d)return false;
                for(int i=0;i<z;i++){
                    int j=idx[i],x=s[j];
                    I p=0,l=0;
                    for(int y=0;y<z;y++){
                        int k=idx[y],t=min(x,s[k]),count=n[k]-(j==k);
                        p+=count*t*sqr(w[k]);l+=count*sqr(t)*w[k];
                    }
                    if(2*p<3*x*(sqr(d)-sqr(w[j]))||l<3*sqr(x)*(d-w[j]))return false;
                }
            }
        }
        return true;
    }
};
