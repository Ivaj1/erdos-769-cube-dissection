#define main generator_main
#include "fast.cpp"
#undef main
// First extension by the nonintegral squares on a witness section.
int main(){
  init();warm();
  ofstream file("choices.txt");
  auto aa=loadAnchors();
  for(int c=1;c<=10;c++){
    int T= c<=3?37:c<=5?35:c==6?33:c<=10?32:0;
    Gen g;g.run(T,c,10);
    map<pair<int,int>,int> least;
    for(auto&a:g.possibilities){
       int hit=0,i=0;
       for(auto &[key,A]:aa){
           int index=i++;int q=key[0];
           if(q-key.back()<c||q>6)continue;
           bool gap=false;for(int h=1;h<=q-key[1];h++)if(find(key.begin()+1,key.end(),h)==key.end())gap=true;
           if(gap){hit|=1<<index;continue;}
           Sizes all{q*a.f},low{0};
           for(int j=1;j<key.size();j++)all.push_back(key[j]*a.f),low.push_back(1);
           for(int j=0;j<a.m;j++){
              int k=lower_bound(all.begin()+1,all.end(),a.a[j],greater<Z>())-all.begin();
              if(k==all.size()||all[k]!=a.a[j]){
                 all.insert(all.begin()+k,a.a[j]);low.insert(low.begin()+k,1);
              }else low[k]++;
           }
           if(all.size()>=10 || PlaneCheck().run(all,low,A,key))hit|=1<<index;
       }
       file<<hit<<" "<<c<<" "<<a.f<<" "<<a.score;
       for(int i=0;i<a.m;i++)file<<" "<<a.a[i];file<<"\n";
       auto z=make_pair(a.m,a.f);
       int lo=(a.score+9999)/10000;
       if(!least.count(z)||least[z]>lo)least[z]=lo;
    }
    for(auto [p,n]:least)cout<<c<<" "<<p.first<<" "<<p.second<<" "<<n<<"\n";
    cerr<<c<<" "<<g.possibilities.size()<<" "<<least.size()<<" time="<<double(clock())/CLOCKS_PER_SEC<<"\n";
  }
}
