package cz.krovak.mazlicek;

import android.annotation.SuppressLint;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.AudioTrack;
import android.media.MediaRecorder;
import android.media.PlaybackParams;

import java.util.ArrayDeque;
import java.util.Arrays;

/** Poslouchá, a co uslyší, zopakuje jiným hláskem. Zvuk je jen v paměti a po přehrání se zahodí. */
class Papousek {
    interface Posluchac { void hlas(String co, float uroven); }

    private static final int HZ = 44100, BLOK = 1024, MAX_BLOKU = 8 * HZ / BLOK, TICHO_BLOKU = (int) (0.65 * HZ / BLOK);
    private final Posluchac ven;
    private volatile Thread vlakno;

    Papousek(Posluchac p) { ven = p; }

    synchronized void start(float vyska) {
        stop();
        Thread t = new Thread(() -> bez(vyska), "papousek");
        vlakno = t;
        t.start();
    }

    synchronized void stop() {
        Thread t = vlakno;
        vlakno = null;
        if (t != null) t.interrupt();
    }

    private boolean bezi() { return Thread.currentThread() == vlakno; }

    private static float sila(short[] d, int od, int n) {
        double s = 0;
        int k = Math.min(d.length, od + n);
        if (k <= od) return 0;
        for (int i = od; i < k; i++) s += (double) d[i] * d[i];
        return (float) (Math.sqrt(s / (k - od)) / 32768.0);
    }

    private void bez(float vyska) {
        try {
            while (bezi()) {
                short[] z = nahraj();
                if (z == null || !bezi()) break;
                prehraj(z, vyska);
            }
        } catch (InterruptedException ignored) {
            // konec na přání
        } catch (Exception e) {
            if (bezi()) ven.hlas("nelze", 0);
        }
    }

    @SuppressLint("MissingPermission")
    private short[] nahraj() {
        int min = AudioRecord.getMinBufferSize(HZ, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
        AudioRecord r = new AudioRecord(MediaRecorder.AudioSource.MIC, HZ, AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT, Math.max(min, BLOK * 8));
        try {
            if (r.getState() != AudioRecord.STATE_INITIALIZED) throw new IllegalStateException("mikrofon");
            r.startRecording();
            ven.hlas("posloucham", 0);
            ArrayDeque<short[]> pred = new ArrayDeque<>();
            short[] zaznam = null;
            int delka = 0, ticho = 0, n = 0;
            float sum = 0.004f;
            while (bezi()) {
                short[] b = new short[BLOK];
                int c = r.read(b, 0, BLOK);
                if (c <= 0) throw new IllegalStateException("cteni");
                float s = sila(b, 0, c);
                if (++n < 6) continue; // lupnutí po zapnutí
                if (n % 3 == 0) ven.hlas("uroven", Math.min(1f, s * 10f));
                if (zaznam == null) {
                    pred.addLast(b);
                    if (pred.size() > 14) pred.removeFirst();
                    if (s > Math.max(0.011f, sum * 3.2f)) {
                        zaznam = new short[(MAX_BLOKU + 20) * BLOK];
                        for (short[] p : pred) { System.arraycopy(p, 0, zaznam, delka, BLOK); delka += BLOK; }
                    } else {
                        sum = sum * 0.96f + s * 0.04f;
                    }
                } else {
                    System.arraycopy(b, 0, zaznam, delka, BLOK);
                    delka += BLOK;
                    ticho = s < Math.max(0.007f, sum * 2f) ? ticho + 1 : 0;
                    if (ticho > TICHO_BLOKU || delka > MAX_BLOKU * BLOK)
                        return Arrays.copyOf(zaznam, Math.max(BLOK * 4, delka - Math.max(0, ticho - 4) * BLOK));
                }
            }
            return null;
        } finally {
            try { r.stop(); } catch (IllegalStateException ignored) { }
            r.release();
        }
    }

    private void prehraj(short[] z, float vyska) throws InterruptedException {
        int spicka = 1;
        for (short x : z) spicka = Math.max(spicka, Math.abs((int) x));
        float zesil = Math.min(6f, 29000f / spicka);
        for (int i = 0; i < z.length; i++) z[i] = (short) (z[i] * zesil);
        AudioTrack t = new AudioTrack.Builder()
                .setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                .setAudioFormat(new AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                        .setSampleRate(HZ).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                .setTransferMode(AudioTrack.MODE_STATIC)
                .setBufferSizeInBytes(z.length * 2)
                .build();
        try {
            t.write(z, 0, z.length);
            try {
                t.setPlaybackParams(new PlaybackParams().setPitch(vyska).setSpeed(vyska > 1 ? 1.12f : 0.95f));
            } catch (RuntimeException e) {
                t.setPlaybackRate((int) (HZ * vyska)); // starší telefony
            }
            ven.hlas("mluvi", 0);
            t.play();
            long konec = System.currentTimeMillis() + z.length * 1000L / HZ * 2 + 500;
            while (bezi() && System.currentTimeMillis() < konec) {
                int kde = t.getPlaybackHeadPosition();
                if (kde >= z.length - 200 || t.getPlayState() != AudioTrack.PLAYSTATE_PLAYING) break;
                ven.hlas("uroven", Math.min(1f, sila(z, kde, 1600) * 4.2f));
                Thread.sleep(50);
            }
            if (bezi()) { ven.hlas("konec", 0); Thread.sleep(180); }
        } finally {
            try { t.stop(); } catch (IllegalStateException ignored) { }
            t.release();
        }
    }
}
