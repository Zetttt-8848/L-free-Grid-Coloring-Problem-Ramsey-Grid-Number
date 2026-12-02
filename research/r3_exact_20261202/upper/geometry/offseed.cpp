// Literal enumeration on (x,y), ordered by x and then y, normalized by first occurrence.
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <vector>
using Edge = std::array<int,3>;
struct Search {
    int order, budget, cells;
    uint64_t limit, visited = 0, leaves = 0;
    bool cancelled = false;
    std::vector<std::vector<Edge>> ending;
    std::vector<int> col, first;
    std::vector<uint64_t> layer;
    Search(int n,int b,uint64_t l): order(n),budget(b),cells(n*(n-1)/2),limit(l),
        ending(cells),col(cells),layer(cells+1) {}
    static int id(int x,int y){return x*(x-1)/2+y;}
    void visit(int k,int maxcolor,int cost){
        if(cancelled)return;
        if(visited>=limit){cancelled=true;return;}
        ++visited;++layer[k];
        if(k==cells){++leaves;if(first.empty())first=col;return;}
        for(int c=0;c<=std::min(2,maxcolor+1);++c){
            int needed=cost;bool ok=true;
            for(auto [p,q,charge]:ending[k]){
                int a=col[p],b=col[q];
                if(a==b && a==c){ok=false;break;}
                if(a!=b && a!=c && b!=c){needed+=charge;if(needed>budget){ok=false;break;}}
            }
            if(ok){col[k]=c;visit(k+1,std::max(maxcolor,c),needed);}
            if(cancelled)return;
        }
    }
    void run(){
        int hits=0,i=0,mark;
        std::vector<int> free_edges(order*(order-1)*(order-2)/6,0);
        while(std::cin>>mark){
            if(mark<0 || mark>=int(free_edges.size()) || free_edges.at(mark))throw std::runtime_error("bad support");
            free_edges[mark]=1; ++hits;
        }
        for(int x=1;x<order;++x)for(int y=0;y<x;++y)for(int d=1;x+d<order;++d){
            ending[id(x+d,y+d)].push_back({id(x,y),id(x+d,y),1-free_edges.at(i++)});
        }
        visit(0,-1,0);
        std::cout<<"{\"order\":"<<order<<",\"budget\":"<<budget<<",\"free_edges\":"<<hits
                 <<",\"complete\":"<<(cancelled?"false":"true")<<",\"nodes\":"<<visited
                 <<",\"leaves\":"<<leaves<<",\"first\":\"";
        for(int c:first)std::cout<<c;
        std::cout<<"\",\"nodes_by_prefix_length\":[";
        for(int k=0;k<=cells;++k)std::cout<<(k?",":"")<<layer[k];
        std::cout<<"]}\n";
    }
};
int main(int argc,char**argv){
    if(argc!=4)return 2;
    Search search(std::stoi(argv[1]),std::stoi(argv[2]),std::stoull(argv[3]));search.run();
}
