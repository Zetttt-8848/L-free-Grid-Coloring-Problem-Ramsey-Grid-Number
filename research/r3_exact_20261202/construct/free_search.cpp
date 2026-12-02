// Conflict-weighted single-cell search. Three colors, all grid cells mutable.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using Tri=array<int,3>;
using Count=array<int,3>;
struct Search {
    int n; mt19937 rng;
    vector<int> colors,best,penalty,slots,bad;
    vector<vector<array<int,3>>> near;
    vector<Tri> edges;
    vector<Count> cost;
    Search(int side,vector<int> g,int seed):n(side),rng(seed),colors(g),best(g),near(n*n),cost(n*n,Count{0,0,0}){
        for(int x=0;x<n;x++)for(int y=0;y<n;y++)for(int d=1;x+d<n && y+d<n;d++){
            Tri t={x*n+y,(x+d)*n+y,(x+d)*n+(y+d)};
            int i=edges.size();edges.push_back(t);penalty.push_back(1);slots.push_back(-1);
            for(int j=0;j<3;j++){
                int p=t[j],q=t[(j+1)%3],r=t[(j+2)%3];
                near[p].push_back({i,q,r});
                if(colors[q]==colors[r])cost[p][colors[q]]++;
            }
            if(colors[t[0]]==colors[t[1]] && colors[t[0]]==colors[t[2]]){
                slots[i]=bad.size();bad.push_back(i);
            }
        }
    }
    void set(int p,int v){
        int old=colors[p];
        if(v==old)return;
        for(auto [i,q,r]:near[p]){
            int cq=colors[q],cr=colors[r],w=penalty[i];
            if(cq==old)cost[r][old]-=w;
            if(cr==old)cost[q][old]-=w;
            if(cq==v)cost[r][v]+=w;
            if(cr==v)cost[q][v]+=w;
            if(cq==cr && cq==old){
                int tail=bad.back();bad[slots[i]]=tail;slots[tail]=slots[i];bad.pop_back();slots[i]=-1;
            }
            if(cq==cr && cq==v){slots[i]=bad.size();bad.push_back(i);}
        }
        colors[p]=v;
    }
    void weigh(){
        for(auto e:bad){
            penalty[e]++;
            for(int p:edges[e])cost[p][colors[p]]++;
        }
    }
    unsigned sample(unsigned k){return rng()%k;}
    void run(int limit){
        int bestval=bad.size(),done=0;
        for(int t=0;t<limit && !bad.empty();t++){
            auto triple=edges[bad[sample(bad.size())]];
            vector<pair<int,int>> options;
            int minimum=100000000;
            for(int p:triple)for(int c=0;c<3;c++)if(c!=colors[p]){
                int delta=cost[p][c]-cost[p][colors[p]];
                if(delta<minimum){minimum=delta;options.clear();}
                if(delta==minimum)options.emplace_back(p,c);
            }
            auto [p,v]=options[sample(options.size())];
            if(minimum>=0 && sample(4)==0)weigh();
            if(sample(100)<7){p=triple[sample(3)];v=(colors[p]+1+sample(2))%3;}
            set(p,v);done++;
            if((int)bad.size()<bestval){bestval=bad.size();best=colors;}
        }
        cout<<done<<" "<<bestval<<"\n";
        for(auto p:best)cout<<p<<" ";
        cout<<"\n";
    }
};
int main(int argc,char**argv){
    if(argc!=3)return 2;int n;cin>>n;if(n!=21)return 2;
    vector<int> g(n*n);for(auto&v:g)if(!(cin>>v)||v<0||v>2)return 2;
    Search(n,g,stoi(argv[1])).run(stoi(argv[2]));
}
