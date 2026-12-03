import java.util.*;
/** Propagate constraints on a 16-square with an embedded 9-square fixed. */
class Reduce {
    final int n=16, inner=9;
    final int[][] edges;
    final int[] fixedIndex = new int[n*n];
    final int[][] one,two,three;
    int alive;
    final Map<String,Integer> coreCounts=new TreeMap<>();
    Reduce(){
        Arrays.fill(fixedIndex,-1);
        for(int x=0;x<9;x++)for(int y=0;y<9;y++)fixedIndex[(4+x)*n+3+y]=9*x+y;
        List<int[]> a=new ArrayList<>(),b=new ArrayList<>(),c=new ArrayList<>(),all=new ArrayList<>();
        for(int x=0;x<n;x++)for(int y=0;y<n;y++)for(int d=1;x+d<n&&y+d<n;d++){
            int[] e={x*n+y,(x+d)*n+y,(x+d)*n+y+d};all.add(e);
            List<Integer> f=new ArrayList<>(),v=new ArrayList<>();
            for(int i:e){if(fixedIndex[i]>=0)f.add(fixedIndex[i]);else v.add(i);}
            if(v.size()>0){
                f.addAll(v);
                (v.size()==1?a:v.size()==2?b:c).add(f.stream().mapToInt(i->i).toArray());
            }
        }
        edges=all.toArray(new int[0][]);one=a.toArray(new int[0][]);two=b.toArray(new int[0][]);three=c.toArray(new int[0][]);
    }
    String canonical(int[] word){
        String best=null;
        for(int reflect=0;reflect<2;reflect++){
            StringBuilder s=new StringBuilder();Map<Integer,Integer> names=new HashMap<>();
            for(int i=0;i<8;i++)for(int j=0;j<8;j++){
                int u=reflect==0?i:7-j,v=reflect==0?j:7-i;
                int color=word[(u+1)*9+v];
                if(!names.containsKey(color))names.put(color,names.size());
                s.append(names.get(color));
            }
            String text=s.toString();if(best==null||text.compareTo(best)<0)best=text;
        }
        return best;
    }
    void check(int[] word){
        int[] domain=new int[n*n];Arrays.fill(domain,7);
        for(int[] e:one)if(word[e[0]]==word[e[1]]){
            domain[e[2]] &= 7^word[e[0]];
            if(domain[e[2]]==0)return;
        }
        boolean changed;
        do{
            changed=false;
            for(int[] e:two){
                int col=word[e[0]],i=e[1],j=e[2];
                if(domain[i]==col&&(domain[j]&col)!=0){domain[j]^=col;changed=true;if(domain[j]==0)return;}
                if(domain[j]==col&&(domain[i]&col)!=0){domain[i]^=col;changed=true;if(domain[i]==0)return;}
            }
            for(int[] e:three)for(int t=0;t<3;t++){
                int i=e[t],j=e[(t+1)%3],k=e[(t+2)%3],a=domain[i];
                if(a==domain[j]&&Integer.bitCount(a)==1&&(domain[k]&a)!=0){
                    domain[k]^=a;changed=true;if(domain[k]==0)return;
                }
            }
        }while(changed);
        alive++;coreCounts.merge(canonical(word),1,Integer::sum);
    }
    public static void main(String[] args)throws Exception{
        byte[] bin=java.nio.file.Files.readAllBytes(java.nio.file.Path.of(args[0]));
        if(bin.length!=877248*81)throw new AssertionError("bad equality census");
        Reduce r=new Reduce();int[] word=new int[81];
        for(int i=0;i<bin.length;i+=81){
            for(int k=0;k<81;k++)word[k]=bin[i+k];
            r.check(word);
        }
        System.out.println("surviving colorings "+r.alive);
        r.coreCounts.forEach((s,c)->System.out.println(s+" "+c));
    }
}
