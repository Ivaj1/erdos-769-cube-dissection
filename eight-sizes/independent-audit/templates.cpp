// Check covering rules against all grid cells, including the reflected halves.
// No import from the generator or the schedule checker.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Counts=array<int,4>;
using Word=uint64_t;
struct Line { Word word=0; Counts n{}; };
struct Plane { Counts n{}; Line along[2][12]{}; };
int main(int argc,char**argv){
 assert(argc==3);
 string ref=string(argv[1])+"/", prev=string(argv[2])+"/";
 set<pair<int,vector<int>>> families;
 ifstream tri(prev+"tri.txt"),nets(prev+"fullnet.txt"),stats(ref+"axes.log");
 string str;
 while(getline(tri,str)){
   istringstream in(str);int q,c,s,t;in>>q>>c;vector<int> a;
   while(in>>s>>t)a.push_back(s);
   families.emplace(q,a);
 }
 vector<pair<int,vector<int>>> patterns;
 while(getline(nets,str)){
   istringstream in(str);int q,t;in>>q;vector<int> a;
   while(in>>t)a.push_back(t);
   patterns.emplace_back(q,a);
 }
 assert(families.size()==18 && patterns.size()==17);
 int id=0,restricted=0,total=0,ntemplates=0,selected=0;
 for(auto [q,d]:families){
   if(++id<=2)continue;
   int k=d.size();assert(q<=12 && k<=4 && k>=2);
   ifstream rules(ref+"rule"+to_string(id)+".txt");
   int v,m;rules>>v>>m;assert(v==q&&m==k);
   for(int s:d){rules>>v;assert(s==v);}
   int nr; rules>>nr;assert(nr>0);
   set<string> cover;
   for(int i=0;i<nr;i++){
      string row,rev;
      for(int j=0;j<(2+q)*k;j++){assert(rules>>v);assert(v>=0&&v<=47);row+=char(v);}
      rev=row.substr(0,2*k);
      for(int j=q+1;j>=2;--j)rev+=row.substr(k*j,k);
      cover.insert(row);cover.insert(rev);
   }
   assert(!(rules>>v));selected+=nr;
   vector<Plane> tiles;
   for(auto&[den,sizes]:patterns){
      if(q%den)continue;
      Counts stock{};bool ok=true;
      for(int a:sizes){
         int i=find(d.begin(),d.end(),a*(q/den))-d.begin();
         if(i==k){ok=false;break;} stock[i]++;
      }
      if(!ok)continue;
      Plane P; P.n=stock;int board[12][12]={};
      function<void(int)> fill=[&](int h){
        while(h<q*q&&board[h%q][h/q])++h;
        if(h==q*q){assert(stock==Counts{});tiles.push_back(P);return;}
        int x=h%q,y=h/q;
        for(int i=0;i<k;i++){
          int a=d[i];if(!stock[i]||x+a>q||y+a>q)continue;
          bool free=true;
          for(int u=x;u<x+a;u++)for(int w=y;w<y+a;w++)if(board[u][w])free=false;
          if(!free)continue;
          auto toggle=[&](int delta){
            for(int u=x;u<x+a;u++)for(int w=y;w<y+a;w++){
              board[u][w]^=1;
              P.along[0][u].word^=Word(i+1)<<(4*w);
              P.along[1][w].word^=Word(i+1)<<(4*u);
            }
            for(int u=0;u<a;u++){
              P.along[0][x+u].n[i]+=delta;P.along[1][y+u].n[i]+=delta;
            }
            stock[i]-=delta;
          };
          toggle(1);fill(h+1);toggle(-1);
        }
      };
      fill(0);
   }
   int half=0,all=0;
   for(int x=0;x<q;x++)for(int y=0;y<q;y++){
      map<pair<Word,Word>,vector<const Plane*>> index;
      for(auto&C:tiles)index[{C.along[0][x].word,C.along[1][y].word}].push_back(&C);
      for(auto&A:tiles)for(auto&B:tiles){
        const auto& zline=A.along[0][y];
        if(zline.word!=B.along[0][x].word)continue;
        for(int z=0;z<q;z++){
           const auto& yline=A.along[1][z];const auto& xline=B.along[1][z];
           auto p=index.find({yline.word,xline.word});if(p==index.end())continue;
           int center=((zline.word>>(4*z))&15)-1;
           for(auto C:p->second){
             Counts n{};int mass=0,nabove=0;bool ok=true;
             for(int i=0;i<k;i++){
                int a=d[i];
                n[i]=A.n[i]+B.n[i]+C->n[i]-xline.n[i]-yline.n[i]-zline.n[i]+(i==center);
                assert(n[i]>=0);nabove+=n[i];int e=q/a;
                if(!n[i]||nabove>e*e*e||(nabove>=2&&a+d.front()>q))ok=false;
                mass+=n[i]*a*a*a;
             }
             if(!ok||mass>=q*q*q)continue;
             ++all;if(2*x<q&&2*y<q&&2*z<q)++half;
             auto covered=[&](const Plane& a,int u,const Plane& b,int w,const Line& common){
                string code;
                for(int j:{0,1})for(int i=0;i<k;i++){
                   int fixed=a.n[i]+b.n[i]-common.n[i];assert(n[i]>=fixed&&fixed>=0);
                   code+=char(j?n[i]-fixed:fixed);
                }
                for(int l=0;l<q;l++)for(int i=0;i<k;i++){
                   int h=a.along[u][l].n[i]+b.along[w][l].n[i]-(((common.word>>(4*l))&15)==Word(i+1));
                   assert(h>=0); code+=char(h);
                }
                return cover.count(code)>0;
             };
             assert(covered(A,1,B,1,zline)||covered(A,0,*C,1,yline)||covered(B,0,*C,0,xline));
           }
        }
      }
   }
   int idx,den,ar,squares,rows,pins,groups;assert(stats>>idx>>den>>ar>>squares>>rows>>pins>>groups);
   assert(idx==id&&den==q&&ar==k&&squares==int(tiles.size())&&rows==half);
   total+=all;restricted+=half;ntemplates+=pins;
   cout<<id<<" grids "<<tiles.size()<<" restricted "<<half<<" all "<<all<<" rules "<<nr<<endl;
 }
 cout<<"covered "<<total<<" restricted "<<restricted<<" templates "<<ntemplates<<" selected "<<selected<<endl;
 assert(restricted==955050&&ntemplates==2239);
}
