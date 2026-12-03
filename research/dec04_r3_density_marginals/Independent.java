import java.nio.file.*;
import java.util.*;
import java.math.BigInteger;

/** Integer geometry and a separate exhaustive generation of all eight-point systems. */
class Independent {
    static final int V=8;
    static final int[] m={1264,424,128,36,10,3,1,0,0};
    static final List<Integer> triples=new ArrayList<>();
    static final int[] index=new int[256];
    static final List<Long> reps=new ArrayList<>();
    static final Set<Long> visited=new HashSet<>();
    static final List<int[]> perms=new ArrayList<>();
    static int labeled=0,negative=0;
    static void check(boolean b){if(!b)throw new AssertionError();}
    static int[] bits(int e){return java.util.stream.IntStream.range(0,V).filter(i->(e&(1<<i))!=0).toArray();}
    static void permutations(int k,int[] p,int taken){
        if(k==V){int[] map=new int[56];for(int i=0;i<56;i++){int q=0;for(int v:bits(triples.get(i)))q|=1<<p[v];map[i]=index[q];}perms.add(map);return;}
        for(int i=0;i<V;i++)if((taken&(1<<i))==0){p[k]=i;permutations(k+1,p,taken|(1<<i));}
    }
    static void linear(int k,long graph,int[] chosen,int length){
        labeled++;
        if(!visited.contains(graph)){
            reps.add(graph);
            for(int[] p:perms){long renamed=0;for(int j=0;j<length;j++)renamed|=1L<<p[chosen[j]];visited.add(renamed);}
        }
        for(int i=k;i<56;i++){
            int e=triples.get(i);boolean compatible=true;
            for(int j=0;j<length;j++)if(Integer.bitCount(e&triples.get(chosen[j]))>1){compatible=false;break;}
            if(compatible){chosen[length]=i;linear(i+1,graph|(1L<<i),chosen,length+1);}
        }
    }
    static List<Integer> unpack(long g){List<Integer> edges=new ArrayList<>();for(int i=0;i<56;i++)if((g&(1L<<i))!=0)edges.add(triples.get(i));return edges;}
    // Fast Boolean-lattice inverse transform: for each coordinate subtract
    // the moment with that coordinate added. This constructs all atoms.
    static int[] atoms(List<Integer> edges,int[] moment){
        int[] a=new int[256];for(int mask=0;mask<256;mask++){
            boolean free=true;for(int e:edges)if((e&mask)==e){free=false;break;}
            if(free)a[mask]=moment[Integer.bitCount(mask)];
        }
        for(int j=0;j<V;j++)for(int mask=0;mask<256;mask++)if((mask&(1<<j))==0)a[mask]-=a[mask|(1<<j)];
        return a;
    }
    static final BigInteger ZERO=BigInteger.ZERO,ONE=BigInteger.ONE;
    static BigInteger[] zero(){BigInteger[] v=new BigInteger[16];Arrays.fill(v,ZERO);return v;}
    static BigInteger[] vec(int... signed){BigInteger[] d=zero();for(int k:signed){int j=Math.abs(k)-1;d[j]=d[j].add(BigInteger.valueOf(Integer.signum(k)));}return d;}
    static void primitive(BigInteger[] row){BigInteger g=ZERO;for(BigInteger x:row)g=g.gcd(x);if(g.compareTo(ONE)>0)for(int i=0;i<row.length;i++)row[i]=row[i].divide(g);}
    // Integer row reductions use a positive factor on the queried expression.
    // Consequently sign is preserved and opposite primitive normals cannot
    // both give strictly positive corner steps.
    static BigInteger[] reduce(BigInteger[] v,BigInteger[][] basis){
        for(int i=0;i<16;i++)if(basis[i]!=null && v[i].signum()!=0){
            BigInteger[] b=basis[i];BigInteger factor=v[i],lead=b[i];check(lead.signum()>0);
            for(int j=0;j<16;j++)v[j]=v[j].multiply(lead).subtract(b[j].multiply(factor));
            primitive(v);
        }
        primitive(v);return v;
    }
    static void insert(BigInteger[] v,BigInteger[][] basis){
        reduce(v,basis);for(int i=0;i<16;i++)if(v[i].signum()!=0){
            if(v[i].signum()<0)for(int j=0;j<16;j++)v[j]=v[j].negate();basis[i]=v;return;
        }
    }
    static boolean vanishes(BigInteger[] v){for(BigInteger x:v)if(x.signum()!=0)return false;return true;}
    static boolean feasible(List<int[]> roles){
        BigInteger[][] b=new BigInteger[16][];List<BigInteger[]> h=new ArrayList<>();
        for(int[] role:roles){int l=1+role[0],e=1+role[1],t=1+role[2];
            insert(vec(l+8,-e-8),b);insert(vec(e,-t),b);insert(vec(e,-l,-t-8,e+8),b);h.add(vec(e,-l));
        }
        for(int i=1;i<=V;i++)for(int j=i+1;j<=V;j++)if(vanishes(reduce(vec(i,-j),b))&&vanishes(reduce(vec(i+8,-j-8),b)))return false;
        List<BigInteger[]> prev=new ArrayList<>();
        for(BigInteger[] v:h){reduce(v,b);if(vanishes(v))return false;BigInteger[] neg=v.clone();for(int i=0;i<16;i++)neg[i]=neg[i].negate();
            for(BigInteger[] w:prev)if(Arrays.equals(w,neg))return false;prev.add(v);}
        return true;
    }
    static boolean possible(List<Integer> edges,int k,List<int[]> roles){
        if(k==edges.size())return true;
        int[] p=bits(edges.get(k));for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(i!=j){
            roles.add(new int[]{p[i],p[j],p[3-i-j]});boolean ok=feasible(roles)&&possible(edges,k+1,roles);roles.remove(roles.size()-1);if(ok)return true;
        }
        return false;
    }
    static void sharp(Path d)throws Exception{
        long[] res=new long[9];int count=0;
        for(String s:Files.readAllLines(d.resolve("sharp.txt"))){
            int[] v=Arrays.stream(s.split(" ")).mapToInt(Integer::parseInt).toArray();check(v.length==19 && v[0]>0 && v[1]>0 && 158%v[1]==0);List<Integer> edges=new ArrayList<>();
            for(int i=0;i<8;i++)for(int j=0;j<8;j++)for(int k=0;k<8;k++){
                int dx=v[3+2*j]-v[3+2*i],dy=v[4+2*k]-v[4+2*j];
                if(dx>0 && dx==dy && v[4+2*i]==v[4+2*j] && v[3+2*j]==v[3+2*k])edges.add((1<<i)|(1<<j)|(1<<k));
            }
            for(int i=0;i<=8;i++){int[] unit=new int[9];unit[i]=1;res[i]+=(long)v[0]*(158/v[1])*atoms(edges,unit)[v[2]];}count++;
        }
        check(Arrays.equals(res,new long[]{53,-158,0,0,0,0,0,0,0}));System.out.println(count+" geometric atom inequalities sum to 53/158 - m1");
    }
    static void checkSet(Path d,String name,boolean wraps)throws Exception{
        List<String> g=Files.readAllLines(d.resolve(name));int n=g.size(),count=0;for(String row:g){check(row.length()==n&&row.matches("[01]+"));count+=row.chars().filter(x->x=='1').count();}
        for(int y=0;y<n;y++)for(int x=0;x<n;x++)if(g.get(y).charAt(x)=='1')for(int h=1;h<n;h++){
            if(!wraps&&(x-h<0||y+h>=n))continue;check(g.get(y).charAt((x-h+n)%n)=='0'||g.get((y+h)%n).charAt(x)=='0');
        }
        System.out.printf("%s: %d of %d sites are occupied%n",name,count,n*n);
    }
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args.length==0?".":args[0]);checkSet(dir,"torus15.txt",true);checkSet(dir,"square27.txt",false);
        for(int i=0;i<V;i++)for(int j=i+1;j<V;j++)for(int k=j+1;k<V;k++){int mask=(1<<i)|(1<<j)|(1<<k);index[mask]=triples.size();triples.add(mask);}
        permutations(0,new int[8],0);linear(0,0,new int[20],0);
        for(long rep:reps){List<Integer> edges=unpack(rep);if(Arrays.stream(atoms(edges,m)).anyMatch(q->q<0)){check(!possible(edges,0,new ArrayList<>()));negative++;}}
        System.out.printf("%d labeled linear systems, %d isomorphism classes, %d negative classes excluded%n",labeled,reps.size(),negative);sharp(dir);
    }
}
