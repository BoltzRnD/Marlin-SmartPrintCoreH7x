package com.triterria.solenoid;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.net.wifi.WifiNetworkSpecifier;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.PatternMatcher;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import java.net.InetAddress;

/** Single-screen controller; Android owns Wi-Fi consent and the board owns timing. */
public final class MainActivity extends Activity {
    private static final int NAVY = Color.rgb(20, 44, 62), TEAL = Color.rgb(0, 127, 117);
    private static final int MUTED = Color.rgb(82, 101, 116), BACKGROUND = Color.rgb(242, 245, 247);
    private final Handler ui = new Handler(Looper.getMainLooper());
    private final EditText[] seconds = new EditText[3];
    private final SeekBar[] sliders = new SeekBar[3];
    private final int[] timing = {2000, 2000, 2000};
    private boolean changing, running, networkRequested, destroyed;
    private int generation;
    private SharedPreferences preferences;
    private ConnectivityManager connectivity;
    private ConnectivityManager.NetworkCallback networkCallback;
    private BridgeClient bridge;
    private TextView status, total;
    private Button connect, trigger;
    private ProgressBar progress;
    private EditText ssid, password, host, port;

    @Override public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        preferences = getSharedPreferences("pwlink", MODE_PRIVATE);
        connectivity = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        for (int i = 0; i < 3; i++) {
            int saved = preferences.getInt("timing" + i, 2000);
            timing[i] = saved >= 0 && saved <= 10000 && saved % 10 == 0 ? saved : 2000;
        }
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN
                | WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        buildScreen();
        render(BridgeClient.State.DISCONNECTED, "Connect to PW-Link to check the controller.");
    }

    private void buildScreen() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(BACKGROUND);
        LinearLayout page = column();
        page.setPadding(dp(20), dp(16), dp(20), dp(24));
        scroll.addView(page);
        setContentView(scroll);
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            scroll.setOnApplyWindowInsetsListener((view, insets) -> {
                android.graphics.Insets bars = insets.getInsets(WindowInsets.Type.systemBars());
                view.setPadding(bars.left, bars.top, bars.right, bars.bottom);
                return insets;
            });
        } else scroll.setFitsSystemWindows(true);

        TextView brand = text("TRITERRIA  /  PW-LINK", 12, TEAL, true);
        page.addView(brand);
        TextView title = text("Solenoid sequence", 30, NAVY, true);
        add(page, title, 5, 4);
        add(page, text("Set three durations. Trigger one sequence.", 15, MUTED, false), 0, 20);

        LinearLayout connectionCard = card();
        connectionCard.addView(text("CONTROLLER", 11, MUTED, true));
        status = text("Disconnected", 15, NAVY, true);
        add(connectionCard, status, 8, 10);
        progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progress.setIndeterminate(true);
        progress.setVisibility(View.GONE);
        connectionCard.addView(progress, new LinearLayout.LayoutParams(-1, dp(5)));
        connect = button("Connect PW-Link", TEAL);
        connect.setOnClickListener(view -> connectWifi());
        add(connectionCard, connect, 5, 0);
        Button settings = new Button(this, null, android.R.attr.borderlessButtonStyle);
        settings.setText("Connection settings");
        settings.setTextColor(MUTED);
        settings.setAllCaps(false);
        connectionCard.addView(settings);
        LinearLayout settingsPanel = column();
        settingsPanel.setVisibility(View.GONE);
        ssid = connectionField(settingsPanel, "Hotspot name (blank = choose CUAV hotspot)",
                preferences.getString("ssid", ""), false);
        password = connectionField(settingsPanel, "Hotspot password",
                preferences.getString("password", "cuavwlink"), true);
        host = connectionField(settingsPanel, "Bridge IPv4 address",
                preferences.getString("host", "192.168.4.1"), false);
        port = connectionField(settingsPanel, "Bridge UDP port (0 = find automatically)",
                preferences.getString("port", "0"), false);
        port.setInputType(InputType.TYPE_CLASS_NUMBER);
        settingsPanel.addView(text("Default receive port: 14550. The app checks Marlin before enabling Trigger.", 12, MUTED, false));
        settings.setOnClickListener(view -> settingsPanel.setVisibility(
                settingsPanel.getVisibility() == View.VISIBLE ? View.GONE : View.VISIBLE));
        connectionCard.addView(settingsPanel);
        add(page, connectionCard, 0, 18);

        String[] names = {"S0 ON", "S0 OFF · wait", "S1 ON"};
        String[] descriptions = {"Open S0 for X seconds", "Wait Y seconds before S1", "Open S1 for Z seconds, then OFF"};
        String[] letters = {"X", "Y", "Z"};
        for (int i = 0; i < 3; i++) {
            final int index = i;
            LinearLayout timingCard = card();
            LinearLayout row = new LinearLayout(this);
            row.setGravity(Gravity.CENTER_VERTICAL);
            LinearLayout labels = column();
            labels.addView(text(letters[i] + "   " + names[i], 18, NAVY, true));
            add(labels, text(descriptions[i], 12, MUTED, false), 3, 0);
            row.addView(labels, new LinearLayout.LayoutParams(0, -2, 1));
            LinearLayout number = column();
            seconds[i] = new EditText(this);
            seconds[i].setId(new int[]{R.id.time_x, R.id.time_y, R.id.time_z}[i]);
            seconds[i].setInputType(InputType.TYPE_CLASS_NUMBER | InputType.TYPE_NUMBER_FLAG_DECIMAL);
            seconds[i].setSingleLine(true);
            seconds[i].setSelectAllOnFocus(true);
            seconds[i].setGravity(Gravity.CENTER);
            seconds[i].setTextSize(23);
            seconds[i].setTextColor(NAVY);
            seconds[i].setContentDescription(letters[i] + " duration in seconds, 0 to 10");
            seconds[i].setText(SequenceMacro.seconds(timing[i]));
            number.addView(seconds[i], new LinearLayout.LayoutParams(dp(92), dp(54)));
            TextView unit = text("seconds", 11, MUTED, false);
            unit.setGravity(Gravity.CENTER);
            number.addView(unit);
            row.addView(number);
            timingCard.addView(row);
            sliders[i] = new SeekBar(this);
            sliders[i].setId(new int[]{R.id.slider_x, R.id.slider_y, R.id.slider_z}[i]);
            sliders[i].setMax(1000);
            sliders[i].setProgress(timing[i] / 10);
            sliders[i].setContentDescription(letters[i] + " duration slider");
            sliders[i].setProgressTintList(ColorStateList.valueOf(TEAL));
            sliders[i].setThumbTintList(ColorStateList.valueOf(TEAL));
            timingCard.addView(sliders[i], new LinearLayout.LayoutParams(-1, dp(48)));
            LinearLayout limits = new LinearLayout(this);
            TextView min = text("0 s", 11, MUTED, false), max = text("10 s", 11, MUTED, false);
            limits.addView(min, new LinearLayout.LayoutParams(0, -2, 1));
            limits.addView(max);
            timingCard.addView(limits);
            sliders[i].setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                @Override public void onProgressChanged(SeekBar seekBar, int value, boolean fromUser) {
                    if (changing || !fromUser) return;
                    changing = true;
                    timing[index] = value * 10;
                    seconds[index].setText(SequenceMacro.seconds(timing[index]));
                    seconds[index].setError(null);
                    changing = false;
                    updateTiming();
                }
                @Override public void onStartTrackingTouch(SeekBar seekBar) { }
                @Override public void onStopTrackingTouch(SeekBar seekBar) { }
            });
            seconds[i].addTextChangedListener(new TextWatcher() {
                @Override public void beforeTextChanged(CharSequence s, int start, int count, int after) { }
                @Override public void onTextChanged(CharSequence s, int start, int before, int count) {
                    if (!changing) updateTiming();
                }
                @Override public void afterTextChanged(Editable editable) { }
            });
            seconds[i].setOnFocusChangeListener((view, focused) -> {
                if (!focused && validTiming(false)) {
                    changing = true;
                    seconds[index].setText(SequenceMacro.seconds(timing[index]));
                    changing = false;
                }
            });
            add(page, timingCard, 0, 12);
        }
        total = text("Total 6.00 s", 15, NAVY, true);
        total.setGravity(Gravity.CENTER);
        add(page, total, 2, 12);
        trigger = button("Trigger sequence", NAVY);
        trigger.setId(R.id.trigger);
        trigger.setTextSize(18);
        trigger.setOnClickListener(view -> triggerSequence());
        page.addView(trigger, new LinearLayout.LayoutParams(-1, dp(62)));
        TextView note = text("S0 → wait → S1 → OFF\nTiming runs on the controller after the sequence is received.", 12, MUTED, false);
        note.setGravity(Gravity.CENTER);
        add(page, note, 12, 0);
        updateTiming();
    }

    private boolean validTiming(boolean showError) {
        boolean valid = true;
        for (int i = 0; i < 3; i++) {
            if (seconds[i] == null) return false;
            try {
                timing[i] = SequenceMacro.parseSeconds(seconds[i].getText().toString());
                seconds[i].setError(null);
                if (sliders[i] != null) sliders[i].setProgress(timing[i] / 10);
            } catch (IllegalArgumentException error) {
                valid = false;
                if (showError) seconds[i].setError("Use 0–10 seconds, up to 2 decimals");
            }
        }
        return valid;
    }

    private void updateTiming() {
        boolean valid = validTiming(false);
        if (total != null) total.setText(valid ? "Total " + SequenceMacro.seconds(timing[0] + timing[1] + timing[2]) + " s" : "Enter three times from 0 to 10 seconds");
        if (trigger != null) trigger.setEnabled(valid && !running && bridge != null && bridge.state() == BridgeClient.State.READY);
    }

    private void triggerSequence() {
        if (!validTiming(true) || bridge == null) return;
        try {
            bridge.trigger(new SequenceMacro(timing[0], timing[1], timing[2]));
            getWindow().getDecorView().clearFocus();
            savePreferences();
            render(BridgeClient.State.RUNNING, "Sending the sequence once…");
        } catch (RuntimeException error) { status.setText(error.getMessage()); updateTiming(); }
    }

    private void connectWifi() {
        if (running) return;
        String permission = Build.VERSION.SDK_INT >= 33 ? Manifest.permission.NEARBY_WIFI_DEVICES : Manifest.permission.ACCESS_FINE_LOCATION;
        if (checkSelfPermission(permission) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(Build.VERSION.SDK_INT >= 33 ? new String[]{permission}
                    : new String[]{permission, Manifest.permission.ACCESS_COARSE_LOCATION}, 10);
            return;
        }
        final InetAddress destination;
        final int remotePort;
        try {
            String[] octets = host.getText().toString().trim().split("\\.", -1);
            if (octets.length != 4) throw new IllegalArgumentException("Enter a bridge IPv4 address.");
            byte[] bytes = new byte[4];
            for (int i = 0; i < 4; i++) {
                if (!octets[i].matches("[0-9]{1,3}")) throw new IllegalArgumentException("Enter a bridge IPv4 address.");
                int part = Integer.parseInt(octets[i]);
                if (part > 255) throw new IllegalArgumentException("Enter a bridge IPv4 address.");
                bytes[i] = (byte) part;
            }
            destination = InetAddress.getByAddress(bytes);
            remotePort = Integer.parseInt(port.getText().toString().trim());
            if (remotePort < 0 || remotePort > 65535) throw new IllegalArgumentException("UDP port must be 0–65535.");
        } catch (Exception error) { status.setText("Check connection settings: " + error.getMessage()); return; }
        savePreferences();
        // Some OEMs reject a second temporary request for an already joined,
        // internet-less hotspot. Bind directly to its on-link Wi-Fi network.
        for (Network existing : connectivity.getAllNetworks()) {
            NetworkCapabilities capabilities = connectivity.getNetworkCapabilities(existing);
            android.net.LinkProperties links = connectivity.getLinkProperties(existing);
            if (capabilities == null || links == null || !capabilities.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) continue;
            boolean onLink = false;
            for (android.net.RouteInfo route : links.getRoutes())
                if (!route.hasGateway() && route.matches(destination)) onLink = true;
            if (onLink) {
                startBridge(existing, destination, remotePort, generation);
                return;
            }
        }
        disconnect();
        final int session = generation;
        try {
            WifiNetworkSpecifier.Builder wifi = new WifiNetworkSpecifier.Builder();
            String name = ssid.getText().toString().trim();
            if (name.isEmpty()) wifi.setSsidPattern(new PatternMatcher("CUAV", PatternMatcher.PATTERN_PREFIX));
            else wifi.setSsid(name);
            String pass = password.getText().toString();
            if (!pass.isEmpty()) wifi.setWpa2Passphrase(pass);
            NetworkRequest request = new NetworkRequest.Builder()
                    .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                    .removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                    .setNetworkSpecifier(wifi.build()).build();
            networkCallback = new ConnectivityManager.NetworkCallback() {
                @Override public void onAvailable(Network network) {
                    ui.post(() -> {
                        if (session != generation || destroyed) return;
                        startBridge(network, destination, remotePort, session);
                    });
                }
                @Override public void onUnavailable() {
                    ui.post(() -> { if (session == generation) failConnection("Could not join PW-Link. Check Wi-Fi, permissions and hotspot password."); });
                }
                @Override public void onLost(Network network) {
                    ui.post(() -> { if (session == generation) failConnection(running
                            ? "Wi-Fi lost. The sequence may still finish onboard; reconnect before another trigger."
                            : "PW-Link Wi-Fi disconnected. Reconnect to check the controller."); });
                }
            };
            networkRequested = true;
            render(BridgeClient.State.CONNECTING, "Choose your PW-Link hotspot in the Android dialog…");
            connectivity.requestNetwork(request, networkCallback, 45000);
        } catch (RuntimeException error) { failConnection("Could not request Wi-Fi: " + error.getMessage()); }
    }

    private void failConnection(String message) {
        boolean wasRunning = running;
        disconnect();
        render(wasRunning ? BridgeClient.State.UNCERTAIN : BridgeClient.State.DISCONNECTED, message);
    }

    private void startBridge(Network network, InetAddress destination, int remotePort, int session) {
        System.out.println("PWLINK NETWORK " + network + " " + connectivity.getLinkProperties(network));
        if (bridge != null) bridge.close();
        bridge = new BridgeClient(destination, remotePort, 14550, network::bindSocket,
                (state, message) -> ui.post(() -> {
                    if (session == generation && !destroyed) render(state, message);
                }));
        bridge.setLoopbackProbe(getIntent().getBooleanExtra("loopback_probe", false));
        bridge.setStockQuery(getIntent().getBooleanExtra("stock_query", false));
        bridge.start();
    }

    private void disconnect() {
        generation++;
        if (bridge != null) { bridge.close(); bridge = null; }
        if (networkCallback != null && networkRequested) {
            try { connectivity.unregisterNetworkCallback(networkCallback); } catch (IllegalArgumentException ignored) { }
        }
        networkRequested = false;
        networkCallback = null;
    }

    private void render(BridgeClient.State state, String message) {
        running = state == BridgeClient.State.RUNNING;
        status.setText(message);
        status.setTextColor(state == BridgeClient.State.READY ? TEAL : NAVY);
        progress.setVisibility(state == BridgeClient.State.CONNECTING || running ? View.VISIBLE : View.GONE);
        connect.setEnabled(!running);
        connect.setText(state == BridgeClient.State.READY ? "Reconnect PW-Link" : "Connect PW-Link");
        trigger.setText(running ? "Sequence running…" : "Trigger sequence");
        for (int i = 0; i < 3; i++) { seconds[i].setEnabled(!running); sliders[i].setEnabled(!running); }
        getWindow().getDecorView().setKeepScreenOn(running);
        updateTiming();
    }

    @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == 10 && grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) connectWifi();
        else if (requestCode == 10) status.setText("Wi-Fi permission is needed to connect. You can enable it in Android app settings.");
    }

    private void savePreferences() {
        SharedPreferences.Editor edit = preferences.edit();
        if (validTiming(false)) for (int i = 0; i < 3; i++) edit.putInt("timing" + i, timing[i]);
        edit.putString("ssid", ssid.getText().toString().trim())
                .putString("password", password.getText().toString())
                .putString("host", host.getText().toString().trim())
                .putString("port", port.getText().toString().trim()).apply();
    }

    @Override protected void onPause() { savePreferences(); super.onPause(); }
    @Override protected void onDestroy() { destroyed = true; disconnect(); super.onDestroy(); }

    private LinearLayout column() { LinearLayout value = new LinearLayout(this); value.setOrientation(LinearLayout.VERTICAL); return value; }
    private LinearLayout card() {
        LinearLayout value = column();
        value.setPadding(dp(16), dp(16), dp(16), dp(12));
        GradientDrawable background = new GradientDrawable();
        background.setColor(Color.WHITE); background.setCornerRadius(dp(16));
        background.setStroke(dp(1), Color.rgb(224, 231, 235)); value.setBackground(background);
        return value;
    }
    private TextView text(String value, int size, int color, boolean bold) {
        TextView view = new TextView(this); view.setText(value); view.setTextSize(size); view.setTextColor(color);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return view;
    }
    private Button button(String title, int color) {
        Button view = new Button(this); view.setText(title); view.setAllCaps(false); view.setTextSize(15);
        view.setTextColor(Color.WHITE); view.setMinHeight(dp(50)); view.setBackgroundTintList(ColorStateList.valueOf(color));
        return view;
    }
    private EditText connectionField(LinearLayout parent, String title, String initial, boolean secret) {
        add(parent, text(title, 12, MUTED, false), 10, 0);
        EditText view = new EditText(this); view.setSingleLine(true); view.setTextSize(14);
        view.setInputType(secret ? InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD
                : InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        view.setText(initial); view.setContentDescription(title);
        parent.addView(view, new LinearLayout.LayoutParams(-1, dp(50)));
        return view;
    }
    private void add(LinearLayout parent, View child, int top, int bottom) {
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.setMargins(0, dp(top), 0, dp(bottom)); parent.addView(child, params);
    }
    private int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }
}
