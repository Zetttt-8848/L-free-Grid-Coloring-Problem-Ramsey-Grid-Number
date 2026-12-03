import java.util.Arrays;
import java.util.Map;
import java.util.TreeMap;

/** Exhaustive ternary search with a global budget, four-color masks unused. */
class Census {
    static int[][] cells;
    static final int[][] normal=new int[8][8], mixed=new int[8][8];
    static final Map<Integer,Long> supportCounts=new TreeMap<>();
    static int[] priority;
    static long nodes;
    static final int n=9;
    static void search(int[] mask) {
        nodes++;
        boolean repeat;
        do {
            repeat=false;
            int spent=0;
            for(int[] e:cells) {
                int a=mask[e[0]],b=mask[e[1]],c=mask[e[2]];
                if((a & mixed[b][c])==0)spent++;
            }
            if(spent>2)return;
            for(int[] e:cells) {
                int a=mask[e[0]],b=mask[e[1]],c=mask[e[2]];
                boolean tight=spent==2 && (a & mixed[b][c])!=0;
                int[][] table=tight?mixed:normal;
                int x=a & table[b][c], y=b & table[c][a], z=c & table[a][b];
                if(x==0||y==0||z==0)return;
                if(x!=a||y!=b||z!=c)repeat=true;
                mask[e[0]]=x;mask[e[1]]=y;mask[e[2]]=z;
            }
        } while(repeat);
        int which=-1,best=-1;
        for(int i=0;i<n*n;i++)if(Integer.bitCount(mask[i])>1){
            int score=1024*(3-Integer.bitCount(mask[i]))+priority[i];
            if(score>best){best=score;which=i;}
        }
        if(which<0){
            int a=-1,b=-1;
            for(int i=0;i<cells.length;i++){
                int[] e=cells[i];int u=mask[e[0]],v=mask[e[1]],w=mask[e[2]];
                if(u!=v && v!=w && u!=w) {if(a<0)a=i;else b=i;}
            }
            if(b<0)throw new AssertionError("Fewer than two rainbows");
            supportCounts.merge(a*cells.length+b,1L,Long::sum);
            return;
        }
        for(int v:new int[]{1,2,4})if((mask[which]&v)!=0){
            int[] sub=mask.clone();sub[which]=v;search(sub);
        }
    }
    public static void main(String[] args) {
        for(int a=1;a<8;a++)for(int b=1;b<8;b++)
            for(int u=1;u<=4;u*=2)if((u&a)!=0)for(int v=1;v<=4;v*=2)if((v&b)!=0){
                mixed[a][b]|=u==v?7^u:u|v;
                normal[a][b]|=u==v?7^u:7;
            }
        java.util.ArrayList<int[]> corners=new java.util.ArrayList<>();
        priority=new int[n*n];
        for(int d=1;d<n;d++)for(int x=0;x<n-d;x++)for(int y=0;y<n-d;y++){
            int[] e={x*n+y,(x+d)*n+y,(x+d)*n+y+d};
            corners.add(e);for(int i:e)priority[i]++;
        }
        cells=corners.toArray(new int[0][]);
        int[] mask=new int[n*n];Arrays.fill(mask,7);
        mask[0]=1; // Uniform color-permutation symmetry.
        search(mask);
        for(var p:supportCounts.entrySet())
            System.out.println(p.getKey()/cells.length+","+p.getKey()%cells.length+" "+p.getValue());
        System.out.println("Total with fixed first label: "+supportCounts.values().stream().mapToLong(Long::longValue).sum());
    }
}
