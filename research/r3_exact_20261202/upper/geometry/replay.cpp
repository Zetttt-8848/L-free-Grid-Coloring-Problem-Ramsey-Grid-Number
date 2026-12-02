// Independent verifier. Fill each fixed-x row in descending y. Detect
// triples on appending their right-angle vertex by intersecting masks of d.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <vector>
struct Counter {
    int n, budget;
    uint64_t cap, nodes=0, leaves=0;
    bool cutoff=false;
    using Row=std::array<unsigned,3>;
    std::array<Row,17> by_x{}, reversed_by_y{};
    unsigned charged[17][17]{};
    Counter(int order,int b,uint64_t lim):n(order),budget(b),cap(lim){
        if(n<3 || n>16)throw std::invalid_argument("order");
        int total=n*(n-1)*(n-2)/6;
        std::vector<bool> free(total);
        int index;
        while(std::cin>>index){
            if(index<0||index>=total||free.at(index))throw std::invalid_argument("index");
            free.at(index)=true;
        }
        // Reconstruct host indices with the documented increasing-base convention.
        index=0;
        for(int base=1;base<n;++base)for(int y=0;y<base;++y)
            for(int end=base+1;end<n;++end){
                if(!free.at(index))charged[end][y]|=1U<<(end-base);
                ++index;
            }
    }
    void run(int x,int y,int palette,int spent){
        if(cutoff)return;
        if(nodes==cap){cutoff=true;return;}
        ++nodes;
        if(x==n){++leaves;return;}
        Row horizontal,vertical;
        for(int c=0;c<3;++c){
            horizontal[c]=reversed_by_y[y][c]>>(n-x);
            vertical[c]=by_x[x][c]>>y;
        }
        for(int c=0;c<=std::min(2,palette);++c){
            if(horizontal[c]&vertical[c])continue;
            int a=(c+1)%3, b=(c+2)%3;
            unsigned rainbow=(horizontal[a]&vertical[b]) | (horizontal[b]&vertical[a]);
            int cost=spent+__builtin_popcount(rainbow&charged[x][y]);
            if(cost>budget)continue;
            unsigned u=1U<<y, v=1U<<(n-x);
            by_x[x][c]^=u;reversed_by_y[y][c]^=v;
            if(y==0)run(x+1,x,std::max(c+1,palette),cost);
            else run(x,y-1,std::max(c+1,palette),cost);
            by_x[x][c]^=u;reversed_by_y[y][c]^=v;
        }
    }
};
int main(int argc,char**argv){
    if(argc!=4)return 2;
    Counter cnt(std::stoi(argv[1]),std::stoi(argv[2]),std::stoull(argv[3]));
    cnt.run(1,0,0,0);
    std::cout<<"{\"order\":"<<cnt.n<<",\"budget\":"<<cnt.budget<<",\"complete\":"
             <<(cnt.cutoff?"false":"true")<<",\"nodes\":"<<cnt.nodes<<",\"leaves\":"<<cnt.leaves<<"}\n";
}
