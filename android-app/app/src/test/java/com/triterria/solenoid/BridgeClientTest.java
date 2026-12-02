package com.triterria.solenoid;

import org.junit.Test;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.BooleanSupplier;
import static org.junit.Assert.*;

public class BridgeClientTest {
    private static final InetAddress LOOPBACK = InetAddress.getLoopbackAddress();
    private static void await(BooleanSupplier condition) throws Exception {
        long end = System.nanoTime() + 3_000_000_000L;
        while (!condition.getAsBoolean() && System.nanoTime() < end) Thread.sleep(10);
        assertTrue("Timed out waiting for client state", condition.getAsBoolean());
    }

    private static final class FakeBridge implements AutoCloseable {
        final DatagramSocket socket = new DatagramSocket(0, LOOPBACK);
        final AtomicInteger macros = new AtomicInteger();
        final List<String> received = new CopyOnWriteArrayList<>();
        volatile boolean complete = true, closed;
        volatile String error;
        FakeBridge() throws Exception {
            Thread thread = new Thread(() -> {
                byte[] bytes = new byte[4096];
                while (!closed) {
                    try {
                        DatagramPacket packet = new DatagramPacket(bytes, bytes.length);
                        socket.receive(packet);
                        String value = new String(packet.getData(), 0, packet.getLength(), StandardCharsets.US_ASCII);
                        received.add(value);
                        if (value.endsWith("M115\n")) {
                            reply(packet, "FIRMWARE_NA");
                            reply(packet, "ME:Marlin simulator\nok\n");
                        } else if (value.contains("M380 S0")) {
                            macros.incrementAndGet();
                            String id = value.split("PWSEQ_START:")[1].split("\n")[0];
                            reply(packet, "PWSEQ_START:" + id + "\n");
                            if (complete) {
                                reply(packet, "PWSEQ_DONE:wrongid\n");
                                reply(packet, "PWSEQ_DONE:" + id + "\n");
                            }
                        }
                    } catch (Exception exception) {
                        if (!closed) error = exception.toString();
                    }
                }
            }, "fake-pwlink");
            thread.setDaemon(true);
            thread.start();
        }
        void reply(DatagramPacket packet, String value) throws Exception {
            byte[] response = value.getBytes(StandardCharsets.US_ASCII);
            socket.send(new DatagramPacket(response, response.length, packet.getAddress(), packet.getPort()));
        }
        @Override public void close() { closed = true; socket.close(); }
    }

    @Test public void handshakeAndOneDatagramMacroComplete() throws Exception {
        List<String> events = new CopyOnWriteArrayList<>();
        try (FakeBridge fake = new FakeBridge();
             BridgeClient client = new BridgeClient(LOOPBACK, fake.socket.getLocalPort(), 0, null,
                     (state, message) -> events.add(state + ":" + message), 1000, 1000)) {
            client.start();
            await(() -> client.state() == BridgeClient.State.READY);
            client.trigger(new SequenceMacro(0, 0, 0));
            await(() -> events.stream().anyMatch(message -> message.contains("Sequence complete")));
            assertEquals(1, fake.macros.get());
            assertEquals(BridgeClient.State.READY, client.state());
            assertNull(fake.error);
        }
    }

    @Test public void noCompletionNeverRetransmitsAndLocksTrigger() throws Exception {
        try (FakeBridge fake = new FakeBridge();
             BridgeClient client = new BridgeClient(LOOPBACK, fake.socket.getLocalPort(), 0, null,
                     (state, message) -> { }, 1000, 150)) {
            fake.complete = false;
            client.start();
            await(() -> client.state() == BridgeClient.State.READY);
            client.trigger(new SequenceMacro(0, 0, 0));
            try { client.trigger(new SequenceMacro(0, 0, 0)); fail("Duplicate trigger accepted"); }
            catch (IllegalStateException expected) { }
            await(() -> client.state() == BridgeClient.State.UNCERTAIN);
            Thread.sleep(200);
            assertEquals(1, fake.macros.get());
            try { client.trigger(new SequenceMacro(0, 0, 0)); fail("Uncertain trigger accepted"); }
            catch (IllegalStateException expected) { }
        }
    }

    @Test public void unreachableBridgeDoesNotEnableTrigger() throws Exception {
        try (DatagramSocket sink = new DatagramSocket(0, LOOPBACK);
             BridgeClient client = new BridgeClient(LOOPBACK, sink.getLocalPort(), 0, null,
                     (state, message) -> { }, 150, 150)) {
            client.start();
            await(() -> client.state() == BridgeClient.State.DISCONNECTED);
            try { client.trigger(new SequenceMacro(0, 0, 0)); fail("Unconnected trigger accepted"); }
            catch (IllegalStateException expected) { }
        }
    }
}
