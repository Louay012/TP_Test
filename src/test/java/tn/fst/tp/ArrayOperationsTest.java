package tn.fst.tp;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;

class ArrayOperationsTest {

    @Test
    void defaultConstructorCreatesAnEmptyArray() {
        ArrayOperations operations = new ArrayOperations();

        assertNotNull(operations);
        assertNotNull(operations.getArray());
        assertEquals(0, operations.getArray().length);
    }

    @Test
    void constructorKeepsTheGivenArray() {
        int[] input = {1, 0, 3};
        ArrayOperations operations = new ArrayOperations(input);

        assertNotNull(operations);
        assertArrayEquals(input, operations.getArray());
        assertSame(input, operations.getArray());
    }

    @Test
    void constructorAcceptsNull() {
        ArrayOperations operations = new ArrayOperations(null);

        assertNotNull(operations);
        assertNull(operations.getArray());
    }
}
