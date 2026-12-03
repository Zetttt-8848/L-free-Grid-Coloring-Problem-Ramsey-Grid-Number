import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.BitSet;
import java.util.List;

// Independent ternary-domain enumerator. A non-singleton color domain always contains its baseline.
public class Independent {
    final int n = 21, sites = n * n;
    final int[] seed = new int[sites], grid = new int[sites], choices = new int[sites], stamp = new int[sites];
    final List<int[]> edges = new ArrayList<>();
    final List<List<Integer>> incidence = new ArrayList<>();
    final BitSet failures = new BitSet();
    int clock=0;
    long nodes=0;

    Independent(String input) throws Exception {
        String text = Files.readString(Path.of(input));
        String marker = "\"rows\":";
        int i = text.indexOf(marker) + marker.length();
        for(int p=0;p<sites;p++){
            while(text.charAt(i)<'0'||text.charAt(i)>'9')i++;
            seed[p]=grid[p]=text.charAt(i++)-'0';
            if(grid[p]<0 || grid[p]>2)throw new IllegalArgumentException();
            choices[p]=7;
            incidence.add(new ArrayList<>());
        }
        for(int y=0;y<n;y++)for(int right=0;right<n;right++)for(int left=0;left<right;left++){
            int top=y+right-left;
            if(top<n){
                int[] edge={n*left+y,n*right+y,n*right+top};
                for(int p:edge)incidence.get(p).add(edges.size());
                edges.add(edge);
            }
        }
        if(edges.size()!=2870)throw new IllegalStateException();
        for(int e=0;e<edges.size();e++)update(e);
        if(failures.cardinality()<2 || failures.cardinality()>3)throw new IllegalStateException();
    }
    void update(int e){
        int[] t=edges.get(e);
        failures.set(e,grid[t[0]]==grid[t[1]] && grid[t[1]]==grid[t[2]]);
    }
    void paint(int p,int c){
        grid[p]=c;
        for(int edge:incidence.get(p))update(edge);
    }
    boolean search(int budget){
        nodes++;
        if(failures.isEmpty())return true;
        if(budget==0)return false;
        int selected=-1, rank=10,need=0;
        clock++;
        for(int e=failures.nextSetBit(0);e>=0;e=failures.nextSetBit(e+1)){
            int options=0;boolean overlap=false;
            for(int p:edges.get(e))if(choices[p]!=1<<grid[p]){
                options+=Integer.bitCount(choices[p])-1;
                if(stamp[p]==clock)overlap=true;
            }
            if(options==0)return false;
            if(options<rank){rank=options;selected=e;}
            if(!overlap){
                if(++need>budget)return false;
                for(int p:edges.get(e))if(choices[p]!=1<<grid[p])stamp[p]=clock;
            }
        }
        // Binary partition on one cell in the selected violation. The left child excludes
        // the baseline value permanently and checks every remaining assignment directly.
        int chosen=-1,best=Integer.MAX_VALUE;
        for(int p:edges.get(selected))if(choices[p]!=1<<grid[p]){
            int degree=incidence.get(p).size();
            if(degree<best){best=degree;chosen=p;}
        }
        int orig=choices[chosen],baseline=grid[chosen];
        for(int c=0;c<3;c++)if(c!=baseline && (orig & 1<<c)!=0){
            choices[chosen]=1<<c;paint(chosen,c);
            if(search(budget-1))return true;
        }
        choices[chosen]=1<<baseline;paint(chosen,baseline);
        if(search(budget))return true;
        choices[chosen]=orig;
        return false;
    }
    public static void main(String[] args) throws Exception {
        Independent model=new Independent(args[0]);
        boolean exists=model.search(Integer.parseInt(args[1]));
        System.out.printf("{\"depth\":%s,\"nodes\":%d,\"status\":\"%s\"}%n",args[1],model.nodes,exists?"WITNESS":"EXHAUSTED");
        if(exists)System.out.println(Arrays.toString(model.grid));
    }
}
