package tn.fst.tp;

/**
 * Simple array utilities used by the graph-coverage TP.
 */
public class ArrayOperations {

    private final int[] array;

    public ArrayOperations() {
        this(new int[0]);
    }

    public ArrayOperations(int[] array) {
        this.array = array;
    }

    public int[] getArray() {
        return array;
    }

    /**
     * Counts the number of zeros in {@code x}.
     *
     * <p>CFG nodes used by {@code NumZeroTest}:
     * <pre>
     * 1: if (x == null)       8: throw new NullPointerException()
     * 2: count = 0            3: i &lt; x.length
     * 4: x[i] == 0            5: count++
     * 6: i++                  7: return count
     * </pre>
     *
     * @param x the array to inspect
     * @return the number of elements equal to zero
     * @throws NullPointerException if {@code x} is {@code null}
     */
    public int numZero(int[] x) {
        if (x == null) {                      // node 1
            throw new NullPointerException(); // node 8
        }

        int count = 0;                        // node 2
        for (int i = 0; i < x.length; i++) {  // nodes 3 and 6
            if (x[i] == 0) {                  // node 4
                count++;                      // node 5
            }
        }
        return count;                         // node 7
    }
}
