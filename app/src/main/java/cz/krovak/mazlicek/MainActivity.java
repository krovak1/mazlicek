package cz.krovak.mazlicek;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.media.AudioManager;
import android.os.Build;
import android.os.Bundle;
import android.util.Log;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.util.Locale;

/** Celá hra běží z přibalených souborů, Java řeší jen okno a mikrofon. */
public class MainActivity extends Activity implements Papousek.Posluchac {
    private static final int ZADOST_MIKROFON = 1;
    private WebView web;
    private Papousek papousek;
    private float cekaVyska = 0;

    @Override
    protected void onCreate(Bundle stav) {
        super.onCreate(stav);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams p = getWindow().getAttributes();
            p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            getWindow().setAttributes(p);
        }
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        web = new WebView(this);
        web.setBackgroundColor(0xFFFFE6C2);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setHapticFeedbackEnabled(false);
        web.setOnLongClickListener(v -> true);
        WebSettings n = web.getSettings();
        n.setJavaScriptEnabled(true);
        n.setDomStorageEnabled(true);
        n.setAllowFileAccess(true);
        n.setMediaPlaybackRequiresUserGesture(false);
        n.setBlockNetworkLoads(true);
        n.setTextZoom(100);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return true; // z apky se nikam neodchází
            }
        });
        web.addJavascriptInterface(new Most(), "Android");
        papousek = new Papousek(this);
        setContentView(web);
        web.loadUrl("file:///android_asset/index.html");
    }

    private void naCelou() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) {
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                    | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
    }

    @Override
    public void onWindowFocusChanged(boolean ma) {
        super.onWindowFocusChanged(ma);
        if (ma) naCelou();
    }

    private class Most {
        @JavascriptInterface
        public void poslouchej(float vyska) {
            runOnUiThread(() -> {
                if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                    papousek.start(vyska);
                } else {
                    cekaVyska = vyska;
                    requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, ZADOST_MIKROFON);
                }
            });
        }

        @JavascriptInterface
        public void prestan() {
            runOnUiThread(() -> {
                cekaVyska = 0;
                papousek.stop();
            });
        }
    }

    @Override
    public void onRequestPermissionsResult(int kod, String[] co, int[] jak) {
        super.onRequestPermissionsResult(kod, co, jak);
        if (kod != ZADOST_MIKROFON) return;
        boolean ano = jak.length > 0 && jak[0] == PackageManager.PERMISSION_GRANTED;
        if (ano && cekaVyska > 0) papousek.start(cekaVyska);
        else if (!ano) hlas("zakazano", 0);
        cekaVyska = 0;
    }

    @Override
    public void hlas(String co, float uroven) {
        if (!"uroven".equals(co)) Log.i("Mazlicek", "hlas: " + co);
        web.post(() -> web.evaluateJavascript(
                String.format(Locale.ROOT, "window.onHlas&&onHlas('%s',%.3f)", co, uroven), null));
    }

    @Override
    protected void onPause() {
        // Dotaz na povolení mikrofonu apku jen krátce zakryje, kvůli němu mluvení nevypínat.
        if (cekaVyska == 0) {
            papousek.stop();
            hlas("konci", 0);
            web.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
    }

    @Override
    protected void onDestroy() {
        papousek.stop();
        web.destroy();
        super.onDestroy();
    }

    @SuppressWarnings("deprecation")
    @Override
    public void onBackPressed() {
        web.evaluateJavascript("!!(window.zpet&&zpet())", v -> {
            if (!"true".equals(v)) finish();
        });
    }
}
