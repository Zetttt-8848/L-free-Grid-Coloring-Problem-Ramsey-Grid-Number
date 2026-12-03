import java.nio.file.Files;
import java.nio.file.Path;
import java.io.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Independent geometric enumeration and literal-occurrence RUP replay. */
class Independent {
    private static void check(boolean test) {if (!test) throw new AssertionError();}
    private static int position(int n, int x, int y) {return y*n-y*(y-1)/2+x-y;}
    private static int cellVar(int n, int x, int y, int c) {return 1+3*position(n,x,y)+c;}
    private static boolean prescribed(String w, int x, int y) {return w.charAt(x)==w.charAt(y);}

    interface Corner {void visit(int left, int bottom, int right, int top);}
    private static int mixedCorners(String word, Corner visit) {
        int total=0, n=word.length();
        for (int h=1; h<n; ++h) for (int right=h; right<n; ++right) {
            int left=right-h;
            for (int bottom=0; bottom<=left; ++bottom) {
                int top=bottom+h, hits=0;
                if(prescribed(word,left,bottom)) hits++;
                if(prescribed(word,right,bottom)) hits++;
                if(prescribed(word,right,top)) hits++;
                if(hits>=2) {visit.visit(left,bottom,right,top);total++;}
            }
        }
        return total;
    }
    private static String sources(Path dir) throws Exception {
        var rows=Files.readAllLines(dir.resolve("sources61.txt"));
        String word=rows.get(0);
        check(word.length()==61 && word.matches("[012]+") && rows.size()==4);
        for(int color=0;color<3;color++) {
            List<Integer> marks=new ArrayList<>();
            for(int i=0;i<61;i++) if(word.charAt(i)=='0'+color) marks.add(i);
            int m=marks.size();String bits=rows.get(1+color);
            check(bits.length()==m*(m-1)/2 && bits.matches("[01]+"));
            int[][] value=new int[61][61];
            for(var a:value) Arrays.fill(a,-1);
            int pos=0;
            for(int u:marks) for(int v:marks) if(u<v) value[v][u]=bits.charAt(pos++)-'0';
            int total=0;
            for (int h=1;h<61;h++) for(int v:marks) if(v+h<61) for(int u:marks) if(u<v) {
                int first=value[v][u], second=value[v+h][u], third=value[v+h][u+h];
                if(second<0 || third<0) continue;
                check(first!=second || second!=third);total++;
            }
            System.out.printf("Color %d: %d marks, %d cells, %d corners%n",color,m,pos,total);
        }
        return word;
    }
    private static void boundary(Path dir,String word,String name) throws Exception {
        var rows=Files.readAllLines(dir.resolve(name));
        int n=word.length();String values=rows.get(1);
        check(rows.size()==2 && rows.get(0).equals(word) && values.matches("[012]+") && values.length()==n*(n+1)/2);
        for(int x=0;x<n;x++) for(int y=0;y<=x;y++) if(prescribed(word,x,y))
            check((x==y)==(values.charAt(position(n,x,y))==word.charAt(x)));
        int count=mixedCorners(word,(l,b,r,t)->{
            char elbow=values.charAt(position(n,r,b));
            check(elbow!=values.charAt(position(n,l,b)) || elbow!=values.charAt(position(n,r,t)));
        });
        System.out.printf("%s: %d cells, %d corners%n",name,values.length(),count);
    }

    // Each active clause is registered at two positions. When neither can
    // move, the other watched literal must be true. The literal trail makes
    // assignments local to a single RUP test. The hash-map of buckets and
    // their physical clause order are independent of the Python replay.
    static final class Watcher {
        final Map<Integer,ArrayList<int[]>> watched=new HashMap<>();
        final List<Integer> units=new ArrayList<>();
        final int[] assignment;
        final int[] trail;
        int count=0, read=0;
        Watcher(int n) {assignment=new int[n+1];trail=new int[n+1];}
        ArrayList<int[]> bucket(int lit) {return watched.computeIfAbsent(lit,k->new ArrayList<>());}
        void add(int[] clause) {
            if(clause.length==1) units.add(clause[0]);
            if(clause.length>1) {bucket(clause[0]).add(clause);bucket(clause[1]).add(clause);}
        }
        boolean assign(int lit) {
            int id=Math.abs(lit);
            if(assignment[id]!=0) return assignment[id]==lit;
            assignment[id]=lit;trail[count++]=lit;return true;
        }
        boolean consistent(int[] extra) {
            for(int lit:units) if(!assign(lit)) return false;
            for(int lit:extra) if(!assign(-lit)) return false;
            while(read<count) {
                int bad=-trail[read++];ArrayList<int[]> list=bucket(bad);
                for(int i=0;i<list.size();) {
                    int[] c=list.get(i);int w=(c[0]==bad)?0:1, other=c[1-w];check(c[w]==bad);
                    if(assignment[Math.abs(other)]==other) {i++;continue;}
                    int j=2;
                    while(j<c.length && assignment[Math.abs(c[j])]==-c[j]) j++;
                    if(j<c.length) {
                        c[w]=c[j];c[j]=bad;bucket(c[w]).add(c);
                        int last=list.size()-1;list.set(i,list.get(last));list.remove(last);
                    } else {
                        if(!assign(other)) return false;
                        i++;
                    }
                }
            }
            return true;
        }
        void verify(int[] literals) {
            check(!consistent(literals));
            while(count>0) assignment[Math.abs(trail[--count])]=0;
            read=0;add(literals);
        }
    }
    private static void obstruction(Path dir,String word) throws Exception {
        int n=word.length(), variables=3*n*(n+1)/2;Watcher checker=new Watcher(variables);
        // Add the geometric constraints first and visit cells in the opposite
        // nesting order to the Python formula builder.
        int corners=mixedCorners(word,(l,b,r,t)->{
            for(int c=2;c>=0;c--) checker.add(new int[]{-cellVar(n,r,t,c),-cellVar(n,r,b,c),-cellVar(n,l,b,c)});
        });
        int clauses=3*corners;
        for(int x=n-1;x>=0;x--) for(int y=x;y>=0;y--) {
            int a=cellVar(n,x,y,0), c=word.charAt(x)-'0';
            if(prescribed(word,x,y)) {checker.add(new int[]{(x==y?1:-1)*(a+c)});clauses++;}
            checker.add(new int[]{a+2,a+1,a});
            checker.add(new int[]{-a-2,-a-1});checker.add(new int[]{-a-2,-a});checker.add(new int[]{-a-1,-a});
            clauses+=4;
        }
        boolean finished=false;int steps=0;
        try(var file=new GZIPInputStream(Files.newInputStream(dir.resolve("proof49.rup.gz")));
            var reader=new BufferedReader(new InputStreamReader(file,java.nio.charset.StandardCharsets.US_ASCII))) {
            String line;
            while((line=reader.readLine())!=null) {
                check(!finished);var s=new StringTokenizer(line);
                int[] clause=new int[s.countTokens()-1];
                for(int k=0;k<clause.length;k++) {
                    int lit=Integer.parseInt(s.nextToken());check(lit!=0 && Math.abs(lit)<=variables);clause[k]=lit;
                }
                check(s.nextToken().equals("0"));checker.verify(clause);steps++;finished=clause.length==0;
            }
        }
        check(finished);System.out.printf("49-letter obstruction: %d variables, %d clauses, %d RUP additions%n",variables,clauses,steps);
    }
    public static void main(String[] args)throws Exception {
        Path dir=Path.of(args.length==0?".":args[0]);String w=sources(dir);
        boundary(dir,w.substring(0,48),"prefix48.txt");boundary(dir,w.substring(1,49),"suffix48.txt");obstruction(dir,w.substring(0,49));
    }
}
