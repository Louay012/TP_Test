package tn.fst.tp;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * Graph-coverage tests for {@link ArrayOperations#numZero(int[])}.
 *
 * <p>CFG nodes:
 * <pre>
 * 1: if (x == null)       8: throw new NullPointerException()
 * 2: count = 0            3: i &lt; x.length
 * 4: x[i] == 0            5: count++
 * 6: i++                  7: return count
 * </pre>
 */
class NumZeroTest {

    private static final String EXCEPTION = "EXCEPTION";

    /**
     * Parses the compact CSV notation used by the tests:
     * {@code null}, {@code []}, {@code 0} or {@code 5,0,0}.
     */
    private static int[] parseArray(String input) {
        if ("null".equals(input)) {
            return null;
        }
        if ("[]".equals(input)) {
            return new int[0];
        }

        String[] values = input.split(",");
        int[] array = new int[values.length];
        for (int i = 0; i < values.length; i++) {
            array[i] = Integer.parseInt(values[i].trim());
        }
        return array;
    }

    private static void verify(String input, String expected) {
        int[] array = parseArray(input);
        ArrayOperations operations = new ArrayOperations();

        if (EXCEPTION.equals(expected)) {
            assertThrows(NullPointerException.class, () -> operations.numZero(array));
        } else {
            assertEquals(Integer.parseInt(expected), operations.numZero(array));
        }
    }

    // ------------------------------------------------------------------
    // 1. Node Coverage (NC)
    // ------------------------------------------------------------------
    @ParameterizedTest(name = "NC: numZero({0}) = {1}")
    @CsvSource(delimiter = ';', value = {
            "null;EXCEPTION", // 1 -> 8
            "0;1"             // 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 3 -> 7
    })
    void nodeCoverage(String input, String expected) {
        verify(input, expected);
    }
    /*
     * Every node is visited at least once, so node coverage is 100%.
     * Taken alone, this method covers 5 of the 6 branches: the missing branch
     * is x[i] != 0, which edgeCoverage covers below.
     */

    // ------------------------------------------------------------------
    // 2. Edge Coverage (EC)
    // ------------------------------------------------------------------
    @ParameterizedTest(name = "EC: numZero({0}) = {1}")
    @CsvSource(delimiter = ';', value = {
            "null;EXCEPTION", // 1 -> 8
            "0;1",            // 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 3 -> 7
            "5;0"             // 1 -> 2 -> 3 -> 4 -> 6 -> 3 -> 7
    })
    void edgeCoverage(String input, String expected) {
        verify(input, expected);
    }
    /* Every edge is traversed: 100% edge coverage and 100% branch coverage. */

    // ------------------------------------------------------------------
    // 3. Edge-Pair Coverage
    // ------------------------------------------------------------------
    @ParameterizedTest(name = "EP: numZero({0}) = {1}")
    @CsvSource(delimiter = ';', value = {
            "null;EXCEPTION", // 1 -> 8
            "[];0",           // 1 -> 2 -> 3 -> 7
            "0;1",            // 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 3 -> 7
            "5,7;0"           // 1 -> 2 -> 3 -> 4 -> 6 -> 3 -> 4 -> 6 -> 3 -> 7
    })
    void edgePairCoverage(String input, String expected) {
        verify(input, expected);
    }
    /*
     * Every pair of adjacent edges is traversed. In particular:
     *   3->4->5 (zero) and 3->4->6 (non-zero),
     *   4->5->6 and 4->6->3,
     *   5->6->3 and 6->3->4,
     *   2->3->7 (empty array) and 6->3->7 (exit after an iteration).
     */

    // ------------------------------------------------------------------
    // 4. Prime-Path Coverage
    // ------------------------------------------------------------------
    @ParameterizedTest(name = "PP: numZero({0}) = {1}")
    @CsvSource(delimiter = ';', value = {
            "null;EXCEPTION", // 1 -> 8
            "[];0",           // 1 -> 2 -> 3 -> 7
            "0;1",            // 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 3 -> 7
            "5,7;0",          // 1 -> 2 -> 3 -> 4 -> 6 -> 3 -> 4 -> 6 -> 3 -> 7
            "5,0;1",          // 1 -> 2 -> 3 -> 4 -> 6 -> 3 -> 4 -> 5 -> 6 -> 3 -> 7
            "5,0,0;2"         // 1 -> 2 -> 3 -> 4 -> 6 -> 3 -> 4 -> 5 -> 6 -> 3 -> 4 -> 5 -> 6 -> 3 -> 7
    })
    void primePathCoverage(String input, String expected) {
        verify(input, expected);
    }
    /*
     * The inputs cover the 11 prime paths of the CFG:
     *   [1,8], [1,2,3,7], [1,2,3,4,5,6], [1,2,3,4,6],
     *   [3,4,5,6,3], [4,5,6,3,4], [5,6,3,4,5], [6,3,4,5,6],
     *   [3,4,6,3], [4,6,3,4], [6,3,4,6].
     */
}
