package com.triterria.solenoid;

import java.io.IOException;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.util.UUID;

/** One worker owns UDP I/O. Actuator payloads are sent exactly once, never retried. */
public final class BridgeClient implements AutoCloseable {
    public enum State { CONNECTING, READY, RUNNING, UNCERTAIN, DISCONNECTED }
    public interface Binder { void bind(DatagramSocket socket) throws IOException; }
    public interface Listener { void update(State state, String message); }

    private final InetAddress host;
    private final int localPort, configuredPort;
    private final Binder binder;
    private final Listener listener;
    private final long handshakeTimeout, completionGrace;
    private volatile boolean closed;
    private volatile DatagramSocket socket;
    private volatile State state = State.DISCONNECTED;
    private String pending, activeId;
    private long completionDeadline;
    private int peerPort;

    public BridgeClient(InetAddress host, int remotePort, int localPort, Binder binder, Listener listener) {
        this(host, remotePort, localPort, binder, listener, 8000, 8000);
    }

    BridgeClient(InetAddress host, int remotePort, int localPort, Binder binder,
                 Listener listener, long handshakeTimeout, long completionGrace) {
        if (remotePort < 0 || remotePort > 65535 || localPort < 0 || localPort > 65535)
            throw new IllegalArgumentException("UDP port must be 1–65535, or 0 for automatic selection.");
        this.host = host; this.configuredPort = remotePort; this.localPort = localPort;
        this.binder = binder; this.listener = listener;
        this.handshakeTimeout = handshakeTimeout; this.completionGrace = completionGrace;
    }

    public State state() { return state; }

    public synchronized void start() {
        if (closed || state != State.DISCONNECTED) throw new IllegalStateException("Client already started.");
        change(State.CONNECTING, "Checking controller…");
        Thread worker = new Thread(this::receiveLoop, "pwlink-udp");
        worker.setDaemon(true);
        worker.start();
    }

    public synchronized void trigger(SequenceMacro macro) {
        if (closed || state != State.READY) throw new IllegalStateException("Connect to the controller first.");
        activeId = UUID.randomUUID().toString().replace("-", "").substring(0, 12);
        pending = macro.gcode(activeId);
        completionDeadline = now() + macro.totalMillis() + completionGrace;
        change(State.RUNNING, "Sequence sent once; waiting for controller confirmation…");
    }

    private void send(String value, int port) throws IOException {
        System.out.println("PWLINK TX " + host.getHostAddress() + ":" + port + " bytes=" + value.length());
        byte[] bytes = value.getBytes(StandardCharsets.US_ASCII);
        socket.send(new DatagramPacket(bytes, bytes.length, host, port));
    }

    private void receiveLoop() {
        StringBuilder input = new StringBuilder();
        boolean firmwareSeen = false;
        long handshakeDeadline = now() + handshakeTimeout, nextProbe = 0;
        try {
            DatagramSocket connection = new DatagramSocket(null);
            socket = connection;
            if (closed) { connection.close(); return; }
            connection.setReuseAddress(false);
            connection.bind(new InetSocketAddress(localPort));
            if (binder != null) binder.bind(connection);
            connection.setSoTimeout(100);
            connection.setBroadcast(true);
            byte[] buffer = new byte[8192];
            while (!closed) {
                if (state == State.CONNECTING && now() >= nextProbe) {
                    if (configuredPort != 0) send("M118 P0 PWLINK_RX_PROBE\nM115\n", configuredPort);
                    else {
                        // 14550 is documented by CUAV; 14555 is a common alternate bridge input.
                        // These are read-only discovery requests, not actuator retries.
                        send("M118 P0 PWLINK_RX_PROBE\nM115\n", 14550);
                        send("M118 P0 PWLINK_RX_PROBE\nM115\n", 14555);
                    }
                    nextProbe = now() + 1500;
                }
                String payload;
                synchronized (this) { payload = pending; pending = null; }
                if (payload != null) send(payload, peerPort);
                try {
                    DatagramPacket packet = new DatagramPacket(buffer, buffer.length);
                    connection.receive(packet);
                    System.out.println("PWLINK RX " + packet.getAddress().getHostAddress() + ":" + packet.getPort() + " bytes=" + packet.getLength());
                    if (!packet.getAddress().equals(host)) continue;
                    input.append(new String(packet.getData(), packet.getOffset(), packet.getLength(), StandardCharsets.UTF_8));
                    int newline;
                    while ((newline = input.indexOf("\n")) >= 0) {
                        String line = input.substring(0, newline).trim();
                        input.delete(0, newline + 1);
                        synchronized (this) {
                            if (state == State.CONNECTING) {
                                if (line.contains("FIRMWARE_NAME:Marlin")) {
                                    firmwareSeen = true;
                                    peerPort = configuredPort != 0 ? configuredPort : packet.getPort();
                                }
                                if (firmwareSeen && line.equals("ok"))
                                    change(State.READY, "Controller ready · Wi-Fi link verified");
                            } else if (state == State.RUNNING && activeId != null) {
                                if (line.equals(SequenceMacro.startMarker(activeId)))
                                    listener.update(State.RUNNING, "Running on controller · timing is onboard");
                                else if (line.equals(SequenceMacro.doneMarker(activeId))) {
                                    activeId = null;
                                    change(State.READY, "Sequence complete · S0 and S1 commanded OFF");
                                } else if (line.startsWith("Error:")) {
                                    change(State.UNCERTAIN, "Controller error. Output state is unconfirmed; reconnect before another run.");
                                }
                            }
                        }
                    }
                    if (input.length() > 16384) throw new IOException("Controller response is too long.");
                } catch (SocketTimeoutException ignored) { /* Check deadlines and pending sends. */ }
                synchronized (this) {
                    if (state == State.CONNECTING && now() > handshakeDeadline)
                        throw new IOException("No Marlin reply. Check hotspot, UART wiring/57600 baud and bridge UDP settings.");
                    if (state == State.RUNNING && now() > completionDeadline)
                        change(State.UNCERTAIN, "No completion reply. The sequence may have run; it was NOT resent. Reconnect to check.");
                }
            }
        } catch (IOException | RuntimeException error) {
            if (!closed) {
                synchronized (this) {
                    change(state == State.RUNNING || state == State.UNCERTAIN ? State.UNCERTAIN : State.DISCONNECTED,
                            "Connection unavailable: " + error.getMessage());
                }
            }
        } finally {
            DatagramSocket connection = socket;
            if (connection != null) connection.close();
        }
    }

    private static long now() { return System.nanoTime() / 1_000_000L; }
    private void change(State next, String message) { state = next; listener.update(next, message); }

    @Override public synchronized void close() {
        closed = true;
        pending = null;
        if (socket != null) socket.close();
        change(State.DISCONNECTED, "Disconnected");
    }
}
