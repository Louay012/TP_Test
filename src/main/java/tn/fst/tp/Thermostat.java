// Authors: Paul Ammann & Jeff Offutt
// Programmable Thermostat
// Chapter 8
// See ThermostatSmtTest.java for the GACC tests

package tn.fst.tp;

import java.util.HashMap;
import java.util.Map;

enum Period {
    MORNING, DAY, EVENING, NIGHT
}

enum DayType {
    WEEKDAY, WEEKEND
}

/**
 * Stores the programmed temperature for each (period, day type) pair.
 */
class ProgrammedSettings {

    private final Map<String, Integer> settings = new HashMap<>();

    public void setSetting(Period period, DayType day, int temperature) {
        settings.put(key(period, day), temperature);
    }

    public int getSetting(Period period, DayType day) {
        return settings.get(key(period, day));
    }

    private static String key(Period period, DayType day) {
        return period.name() + ":" + day.name();
    }
}

/**
 * Programmable thermostat used for the GACC / CFG coverage TP.
 */
public class Thermostat {

    private int curTemp;          // current temperature reading
    private int thresholdDiff;    // temperature difference until the heater turns on
    private int timeSinceLastRun; // time since the heater stopped
    private int minLag;           // minimum waiting time
    private boolean override;     // has the user overridden the program?
    private int overTemp;         // overriding temperature
    private int runTime;          // output: how long the heater should run
    private boolean heaterOn;     // output: should the heater run?
    private Period period;        // morning, day, evening or night
    private DayType day;          // weekday or weekend

    /**
     * Decides whether to turn the heater on, and for how long.
     *
     * <p>The predicate is:
     * <pre>
     * P = (a || (b &amp;&amp; c)) &amp;&amp; d
     * a = curTemp &lt; dTemp - thresholdDiff
     * b = override
     * c = curTemp &lt; overTemp - thresholdDiff
     * d = timeSinceLastRun &gt; minLag
     * </pre>
     *
     * @param pSet the programmed settings
     * @return {@code true} if the heater must be turned on
     */
    public boolean turnHeaterOn(ProgrammedSettings pSet) {
        int dTemp = pSet.getSetting(period, day); // CFG node 1

        // Predicate clauses used by the GACC analysis.
        boolean a = curTemp < dTemp - thresholdDiff;
        boolean b = override;
        boolean c = curTemp < overTemp - thresholdDiff;
        boolean d = timeSinceLastRun > minLag;

        if ((a || (b && c)) && d) { // CFG node 1
            // One minute per degree (Fahrenheit).
            int timeNeeded = Math.abs(dTemp - curTemp); // CFG node 2
            if (override) { // CFG node 3
                timeNeeded = Math.abs(overTemp - curTemp); // CFG node 4
            }
            setRunTime(timeNeeded); // CFG node 5
            setHeaterOn(true);
            return true;
        } else {
            setRunTime(0); // heater off: there is no run time
            setHeaterOn(false); // CFG node 6
            return false;
        }
    }

    public void setCurrentTemp(int temperature) {
        curTemp = temperature;
    }

    public void setThresholdDiff(int delta) {
        thresholdDiff = delta;
    }

    public void setTimeSinceLastRun(int minutes) {
        timeSinceLastRun = minutes;
    }

    public void setMinLag(int minutes) {
        minLag = minutes;
    }

    public void setOverride(boolean value) {
        override = value;
    }

    public void setOverTemp(int temperature) {
        overTemp = temperature;
    }

    // Programmed settings selection
    public void setDay(DayType curDay) {
        day = curDay;
    }

    public void setPeriod(Period curPeriod) {
        period = curPeriod;
    }

    // Outputs of turnHeaterOn
    private void setRunTime(int minutes) {
        runTime = minutes;
    }

    public int getRunTime() {
        return runTime;
    }

    private void setHeaterOn(boolean value) {
        heaterOn = value;
    }

    public boolean getHeaterOn() {
        return heaterOn;
    }
}
