import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPOutputStream;

/** Exhaust the primitive coefficient pairs up to unit multiplication and swapping. */
class Certify {
    static final int SIDE = 15;
    static final int MAX_MODULUS = 50;
    static int[][][] incident;
    static int[] colors, forbidden;
    static ByteArrayOutputStream tree;
    static long nodeCount;

    static int gcd(int a, int b) {
        return b == 0 ? a : gcd(b, a % b);
    }

    static int[][] collectEdges(int modulus, int a, int b) {
        TreeMap<Integer, int[]> edges = new TreeMap<>();
        for (int d = 1; d < SIDE; ++d) {
            for (int x = 0; x + d < SIDE; ++x) {
                for (int y = 0; y + d < SIDE; ++y) {
                    int[] e = {(a*x + b*y) % modulus,
                               (a*(x+d) + b*y) % modulus,
                               (a*(x+d) + b*(y+d)) % modulus};
                    Arrays.sort(e);
                    int key = (e[0] * modulus + e[1]) * modulus + e[2];
                    edges.put(key, e);
                }
            }
        }
        return edges.values().toArray(int[][]::new);
    }

    static void update(int v, int c, int delta) {
        for (int[] pair : incident[v]) {
            int i = pair[0], j = pair[1];
            if (i == j || colors[j] == c) forbidden[3*i+c-1] += delta;
            if (i != j && colors[i] == c) forbidden[3*j+c-1] += delta;
        }
    }

    static int available(int v) {
        int count = 0;
        for (int c = 0; c < 3; ++c) if (forbidden[3*v+c] == 0) ++count;
        return count;
    }

    static void search(int depth, int used) {
        if (depth == colors.length) throw new AssertionError("Feasible word: " + Arrays.toString(colors));
        int v = -1, best = 4;
        for (int i = 0; i < colors.length; ++i) {
            if (colors[i] != 0) continue;
            int count = available(i);
            if (count < best || (count == best && incident[i].length > incident[v].length)) {
                v = i;
                best = count;
                if (count == 0) break;
            }
        }
        tree.write(v);
        for (int c = 1; c <= Math.min(used+1,3); ++c) {
            if (forbidden[3*v+c-1] != 0) continue;
            colors[v] = c;
            update(v, c, 1);
            search(depth+1, Math.max(used,c));
            update(v, c, -1);
            colors[v] = 0;
        }
    }

    static byte[] prove(int modulus, int a, int b) {
        ArrayList<ArrayList<int[]>> links = new ArrayList<>();
        for (int i = 0; i < modulus; ++i) links.add(new ArrayList<>());
        for (int[] e : collectEdges(modulus, a, b)) {
            if (e[0] == e[2]) return new byte[] {(byte)255};
            if (e[0] == e[1] || e[1] == e[2]) {
                links.get(e[0]).add(new int[] {e[2], e[2]});
                links.get(e[2]).add(new int[] {e[0], e[0]});
            } else {
                for (int i = 0; i < 3; ++i)
                    links.get(e[i]).add(new int[] {e[(i+1)%3], e[(i+2)%3]});
            }
        }
        incident = new int[modulus][][];
        for (int i = 0; i < modulus; ++i) incident[i] = links.get(i).toArray(int[][]::new);
        colors = new int[modulus];
        forbidden = new int[3*modulus];
        tree = new ByteArrayOutputStream();
        search(0,0);
        return tree.toByteArray();
    }

    public static void main(String[] args) throws IOException {
        try (DataOutputStream out = new DataOutputStream(new GZIPOutputStream(Files.newOutputStream(Path.of(args[0]))))) {
            int records = 0;
            for (int m = SIDE; m <= MAX_MODULUS; ++m) {
                boolean[][] covered = new boolean[m][m];
                for (int a = 0; a < m; ++a) for (int b = 0; b < m; ++b) {
                    if (covered[a][b] || gcd(gcd(a,b),m) > 1) continue;
                    for (int unit = 1; unit < m; ++unit) {
                        if (gcd(unit,m) != 1) continue;
                        covered[unit*a%m][unit*b%m] = true;
                        covered[unit*b%m][unit*a%m] = true;
                    }
                    byte[] proof = prove(m,a,b);
                    out.writeByte(m);
                    out.writeByte(a);
                    out.writeByte(b);
                    out.writeInt(proof.length);
                    out.write(proof);
                    ++records;
                    nodeCount += proof.length;
                }
            }
            System.out.println("records=" + records + " proof_bytes=" + nodeCount);
        }
    }
}
