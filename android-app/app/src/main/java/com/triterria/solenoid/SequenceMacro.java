package com.triterria.solenoid;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

/** Pure Java timing validation and the native Marlin sequence. */
public final class SequenceMacro {
    public final int xMillis, yMillis, zMillis;

    public SequenceMacro(int xMillis, int yMillis, int zMillis) {
        for (int value : new int[]{xMillis, yMillis, zMillis})
            if (value < 0 || value > 10000 || value % 10 != 0)
                throw new IllegalArgumentException("Use 0–10 seconds, with up to two decimal places.");
        this.xMillis = xMillis;
        this.yMillis = yMillis;
        this.zMillis = zMillis;
    }

    public static int parseSeconds(String value) {
        try {
            String text = value.trim().replace(',', '.');
            if (!text.matches("[0-9]+(?:\\.[0-9]{0,2})?")) throw new NumberFormatException();
            BigDecimal seconds = new BigDecimal(text).setScale(2, RoundingMode.UNNECESSARY);
            if (seconds.signum() < 0 || seconds.compareTo(BigDecimal.TEN) > 0)
                throw new NumberFormatException();
            return seconds.movePointRight(3).intValueExact();
        } catch (ArithmeticException | NumberFormatException error) {
            throw new IllegalArgumentException("Enter a time from 0 to 10 seconds (up to 2 decimals).");
        }
    }

    public static String seconds(int millis) { return String.format(Locale.US, "%.2f", millis / 1000.0); }
    public int totalMillis() { return xMillis + yMillis + zMillis; }
    public static String startMarker(String id) { return "PWSEQ_START:" + id; }
    public static String doneMarker(String id) { return "PWSEQ_DONE:" + id; }

    public String gcode(String id) {
        if (id == null || !id.matches("[A-Za-z0-9]{1,16}"))
            throw new IllegalArgumentException("Invalid sequence identifier.");
        String result = "M118 " + startMarker(id) + "\n"
                + "M381 S0\nM381 S1\nM380 S0\nG4 P" + xMillis
                + "\nM381 S0\nG4 P" + yMillis
                + "\nM380 S1\nG4 P" + zMillis
                + "\nM381 S1\nM118 " + doneMarker(id) + "\n";
        // Keep the complete datagram below the configured 1024-byte UART RX buffer.
        if (result.getBytes(StandardCharsets.US_ASCII).length >= 512)
            throw new IllegalArgumentException("Sequence exceeds the transport limit.");
        return result;
    }
}
