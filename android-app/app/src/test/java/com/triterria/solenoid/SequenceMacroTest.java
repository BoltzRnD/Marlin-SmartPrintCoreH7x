package com.triterria.solenoid;

import org.junit.Test;
import static org.junit.Assert.*;

public class SequenceMacroTest {
    @Test public void parsesLimitsAndDecimalsExactly() {
        assertEquals(0, SequenceMacro.parseSeconds("0"));
        assertEquals(10000, SequenceMacro.parseSeconds("10.00"));
        assertEquals(2000, SequenceMacro.parseSeconds("2"));
        assertEquals(1230, SequenceMacro.parseSeconds("1.23"));
        assertEquals(250, SequenceMacro.parseSeconds("0,25"));
    }

    @Test public void rejectsOutOfRangeAndGcodeInjection() {
        for (String invalid : new String[]{"", "-1", "10.01", "11", "NaN", "Infinity", "1e2", "1.001", "2\nM380 S0", "x"}) {
            try { SequenceMacro.parseSeconds(invalid); fail("Accepted " + invalid); }
            catch (IllegalArgumentException expected) { }
        }
    }

    @Test public void requestedOrderAndTwoSecondDefaults() {
        SequenceMacro macro = new SequenceMacro(2000, 2000, 2000);
        assertEquals(6000, macro.totalMillis());
        assertEquals("M118 PWSEQ_START:test\nM381 S0\nM381 S1\nM380 S0\nG4 P2000\nM381 S0\nG4 P2000\nM380 S1\nG4 P2000\nM381 S1\nM118 PWSEQ_DONE:test\n", macro.gcode("test"));
    }

    @Test public void zeroAndMaximumHaveNoPhoneSideTiming() {
        assertTrue(new SequenceMacro(0, 0, 0).gcode("zero").contains("G4 P0\n"));
        SequenceMacro maximum = new SequenceMacro(10000, 10000, 10000);
        assertEquals(30000, maximum.totalMillis());
        assertEquals(3, maximum.gcode("maximum").split("G4 P10000", -1).length - 1);
        assertTrue(maximum.gcode("maximum").length() < 512);
        assertFalse(maximum.gcode("maximum").contains("S2"));
    }

    @Test public void identifierCannotInjectCommands() {
        try { new SequenceMacro(0, 0, 0).gcode("bad\nM380S0"); fail(); }
        catch (IllegalArgumentException expected) { }
    }
}
