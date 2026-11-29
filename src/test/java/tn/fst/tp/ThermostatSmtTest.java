package tn.fst.tp;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * GACC tests for {@link Thermostat#turnHeaterOn(ProgrammedSettings)}.
 *
 * <p>Predicate:
 * <pre>
 * P = (a || (b &amp;&amp; c)) &amp;&amp; d
 * a = curTemp &lt; dTemp - thresholdDiff
 * b = override
 * c = curTemp &lt; overTemp - thresholdDiff
 * d = timeSinceLastRun &gt; minLag
 * </pre>
 *
 * <p>The five rows below are the minimal GACC set computed by {@code smt.py}.
 * They also cover the three CFG paths:
 * <ul>
 *   <li>p1 = heater on with override (line 8);</li>
 *   <li>p2 = heater on without override (line 10);</li>
 *   <li>p3 = heater off (lines 4, 6 and 7).</li>
 * </ul>
 *
 * <p>GACC pairs (line numbers of the truth table):
 * <ul>
 *   <li>{@code a}: (10, 4) — {@code a=V} on line 10, {@code a=F} on line 4;</li>
 *   <li>{@code b}: (8, 4) — {@code b=V} on line 8, {@code b=F} on line 4;</li>
 *   <li>{@code c}: (8, 6) — {@code c=V} on line 8, {@code c=F} on line 6;</li>
 *   <li>{@code d}: (8, 7) — {@code d=V} on line 8, {@code d=F} on line 7.</li>
 * </ul>
 */
class ThermostatSmtTest {

    private static final int CURRENT_TEMP = 60;
    private static final int THRESHOLD_DIFF = 2;
    private static final int MIN_LAG = 10;

    @ParameterizedTest(name = "line {0}: dTemp={1}, override={2}, overTemp={3}, "
            + "timeSinceLastRun={4} -> on={5}, runTime={6}")
    @CsvSource({
            "4,60,false,63,11,false,0",  // a=F for (10,4), b=F for (8,4)
            "6,60,true,60,11,false,0",   // c=F for (8,6)
            "7,60,true,63,10,false,0",   // d=F for (8,7)
            "8,60,true,63,11,true,3",    // b=V, c=V, d=V
            "10,63,false,60,11,true,3"   // a=V for (10,4)
    })
    void gaccCasesGeneratedBySmtPy(int line, int programmedTemperature,
                                   boolean override, int overrideTemperature,
                                   int timeSinceLastRun, boolean expectedOn,
                                   int expectedRunTime) {
        Thermostat thermostat = thermostat(timeSinceLastRun, override, overrideTemperature);
        ProgrammedSettings settings = morningWeekday(programmedTemperature);

        assertEquals(expectedOn, thermostat.turnHeaterOn(settings), "line " + line);
        assertEquals(expectedOn, thermostat.getHeaterOn(), "line " + line);
        assertEquals(expectedRunTime, thermostat.getRunTime(), "line " + line);
    }

    /**
     * The comparisons are strict: curTemp == dTemp - thresholdDiff is not
     * cold enough to turn the heater on.
     */
    @Test
    void heaterStaysOffAtTheStrictTemperatureBoundary() {
        Thermostat thermostat = thermostat(11, false, 0);
        thermostat.setCurrentTemp(58); // 60 - 2

        assertFalse(thermostat.turnHeaterOn(morningWeekday(60)));
        assertFalse(thermostat.getHeaterOn());
    }

    /**
     * The comparison is strict: timeSinceLastRun == minLag is not enough.
     */
    @Test
    void heaterStaysOffAtTheStrictMinLagBoundary() {
        Thermostat thermostat = thermostat(10, false, 0); // minLag = 10

        assertFalse(thermostat.turnHeaterOn(morningWeekday(70)));
        assertFalse(thermostat.getHeaterOn());
    }

    /**
     * Regression test: an old run time must not survive a call that turns the
     * heater off.
     */
    @Test
    void runTimeIsResetWhenTheHeaterIsTurnedOff() {
        Thermostat thermostat = thermostat(11, false, 0);
        ProgrammedSettings settings = morningWeekday(70);

        assertTrue(thermostat.turnHeaterOn(settings));
        assertEquals(10, thermostat.getRunTime());

        thermostat.setCurrentTemp(70); // now warm enough
        assertFalse(thermostat.turnHeaterOn(settings));
        assertEquals(0, thermostat.getRunTime());
    }

    private static Thermostat thermostat(int timeSinceLastRun, boolean override,
                                         int overrideTemperature) {
        Thermostat thermostat = new Thermostat();
        thermostat.setCurrentTemp(CURRENT_TEMP);
        thermostat.setThresholdDiff(THRESHOLD_DIFF);
        thermostat.setTimeSinceLastRun(timeSinceLastRun);
        thermostat.setMinLag(MIN_LAG);
        thermostat.setOverride(override);
        thermostat.setOverTemp(overrideTemperature);
        thermostat.setPeriod(Period.MORNING);
        thermostat.setDay(DayType.WEEKDAY);
        return thermostat;
    }

    private static ProgrammedSettings morningWeekday(int temperature) {
        ProgrammedSettings settings = new ProgrammedSettings();
        settings.setSetting(Period.MORNING, DayType.WEEKDAY, temperature);
        return settings;
    }
}
