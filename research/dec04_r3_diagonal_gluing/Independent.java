import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/** Independent certificate replay. Requires only the standard JDK. */
class Independent {
    record Edge(int left, int elbow, int top) {}
    static void require(boolean b) { if (!b) throw new AssertionError(); }

    // Number the triangle directly by column offsets in the ordered set.
    static int var(List<Integer> a, int x, int y) {
        int i=Collections.binarySearch(a,y), j=Collections.binarySearch(a,x);
        require(i>=0 && j>i);
        return i*(2*a.size()-i-1)/2+j-i;
    }
    static List<List<Integer>> windows(int n, int width) {
        var result=new ArrayList<List<Integer>>();
        for(int stride=1;stride<n;stride++) for(int residue=0;residue<stride;residue++) {
            var branch=new ArrayList<Integer>();
            for(int x=residue;x<n;x+=stride) branch.add(x);
            int length=Math.min(width,branch.size());
            if(length<2) continue;
            for(int i=0;i+length<=branch.size();i++) result.add(branch.subList(i,i+length));
        }
        return result;
    }
    static Set<Edge> edges(List<Integer> a, List<List<Integer>> places) {
        var out=new HashSet<Edge>();
        var included=new HashSet<>(a);
        for(var window:places) {
            var present=new HashSet<>(window);
            present.retainAll(included);
            // Enumerate the elbow and its left endpoint, then test the top.
            for(int x:present) for(int y:present) if(y<x) for(int l:present) if(l>y && l<x) {
                int top=y+x-l;
                if(present.contains(top)) out.add(new Edge(var(a,l,y),var(a,x,y),var(a,x,top)));
            }
        }
        return out;
    }
    static int size(List<Integer> a) {return a.size()*(a.size()-1)/2;}
    static void checkBits(List<Integer> a, String bits, Set<Edge> edges) {
        require(bits.length()==size(a) && bits.matches("[01]+"));
        for(Edge e:edges) {
            int v=bits.charAt(e.left()-1)+bits.charAt(e.elbow()-1)+bits.charAt(e.top()-1)-3*'0';
            require(v==1 || v==2);
        }
    }
    static List<Integer> normalized(List<Integer> a) {
        // Look for the largest lattice spacing dividing all gaps.
        for(int spacing=a.get(1)-a.get(0);spacing>0;spacing--) {
            final int h=spacing, start=a.get(0);
            if(a.stream().allMatch(x -> (x-start)%h==0)) return a.stream().map(x -> (x-start)/h).toList();
        }
        throw new AssertionError();
    }
    static List<Integer> select(String word, char c, List<Integer> positions) {
        return positions.stream().filter(x -> word.charAt(x)==c).toList();
    }
    static void local(Path dir, String word) throws Exception {
        var cert=new HashMap<List<Integer>,String>();
        for(String line:Files.readAllLines(dir.resolve("models.txt"))) {
            var data=line.split(" ");
            var a=Arrays.stream(data[0].split(",")).map(Integer::parseInt).toList();
            require(data.length==2 && cert.put(a,data[1])==null);
            checkBits(a,data[1],edges(a,List.of(a)));
        }
        var needed=new HashSet<List<Integer>>();
        var places=windows(word.length(),42);
        for(var window:places) for(char c='0';c<='2';c++) {
            var a=select(word,c,window);
            if(a.size()>=3) needed.add(normalized(a));
        }
        require(needed.equals(cert.keySet()));
        System.out.println("Individual window witnesses: "+places.size()+" windows, "+needed.size()+" normalized models");
    }
    static void common(Path dir,String word) throws Exception {
        var records=Files.readAllLines(dir.resolve("joint20.txt"));
        var all=new ArrayList<Integer>();for(int i=0;i<word.length();i++)all.add(i);
        require(records.size()==4 && records.get(0).equals(word));
        var places=windows(word.length(),20);
        for(char c='0';c<='2';c++) {
            var a=select(word,c,all);
            var e=edges(a,places);checkBits(a,records.get(c-'0'+1),e);
            System.out.println("Common width-20 model "+c+": "+a.size()+" marks, "+size(a)+" cells, "+e.size()+" corners");
        }
    }

    // Literal-occurrence lists propagate each newly falsified literal only to
    // the clauses containing it. Clause order and the initial corner builder
    // differ from the Python scan-to-fixpoint replay.
    static final class Propagator {
        final int n;
        final List<List<int[]>> occurrences=new ArrayList<>();
        final List<Integer> units=new ArrayList<>();
        Propagator(int n) {this.n=n;for(int i=0;i<=2*n;i++)occurrences.add(new ArrayList<>());}
        void add(int[] a) {
            if(a.length==1)units.add(a[0]);
            for(int lit:a)occurrences.get(lit+n).add(a);
        }
        boolean conflict(int[] test) {
            byte[] state=new byte[n+1];
            var q=new ArrayDeque<Integer>(units);
            for(int lit:test)q.addLast(-lit);
            while(!q.isEmpty()) {
                int lit=q.removeFirst(), idx=Math.abs(lit);
                byte sign=(byte)Integer.signum(lit);
                if(state[idx]==-sign)return true;
                if(state[idx]==sign)continue;
                state[idx]=sign;
                for(int[] clause:occurrences.get(n-lit)) {
                    boolean sat=false;int fresh=0, last=0;
                    for(int v:clause) {
                        int value=state[Math.abs(v)]*Integer.signum(v);
                        if(value>0){sat=true;break;}
                        if(value==0){fresh++;last=v;}
                    }
                    if(!sat && fresh==0)return true;
                    if(!sat && fresh==1)q.addLast(last);
                }
            }
            return false;
        }
    }
    static void refute(Path dir, String word, int width, String stem) throws Exception {
        var a=Arrays.stream(Files.readString(dir.resolve(stem+".txt")).trim().split(" +")).map(Integer::parseInt).toList();
        require(a.equals(a.stream().distinct().sorted().toList()));
        for(int x:a)require(word.charAt(x)=='1');
        if(stem.equals("local43")) require(a.get(a.size()-1)-a.get(0)+1==43);
        var e=edges(a,windows(word.length(),width));
        var checker=new Propagator(size(a));
        checker.add(new int[]{1});
        for(Edge t:e) {
            checker.add(new int[]{t.left(),t.elbow(),t.top()});
            checker.add(new int[]{-t.left(),-t.elbow(),-t.top()});
        }
        int additions=0;boolean end=false;
        for(String s:Files.readAllLines(dir.resolve(stem+".rup"))) {
            require(!end);
            if(s.startsWith("d "))continue;
            int[] row=Arrays.stream(s.trim().split(" +")).mapToInt(Integer::parseInt).toArray();
            require(row[row.length-1]==0);
            int[] clause=Arrays.copyOf(row,row.length-1);
            for(int lit:clause)require(lit!=0 && Math.abs(lit)<=checker.n);
            require(checker.conflict(clause));
            checker.add(clause);end=clause.length==0;additions++;
        }
        require(end);
        System.out.println("Width-"+width+" refutation: "+a.size()+" marks, "+size(a)+" cells, "+e.size()+" corners, "+additions+" checked additions");
    }
    public static void main(String[] args) throws Exception {
        Path dir=Path.of(args.length==0?".":args[0]);
        String w=Files.readString(dir.resolve("word.txt")).trim();
        require(w.length()==137 && w.matches("[012]+"));
        local(dir,w);common(dir,w);refute(dir,w,21,"core21");refute(dir,w,43,"local43");
    }
}
