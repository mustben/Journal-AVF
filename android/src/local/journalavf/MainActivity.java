package local.journalavf;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowManager;
import android.print.PrintManager;
import android.print.PrintDocumentAdapter;
import android.print.PageRange;
import android.os.CancellationSignal;
import android.os.ParcelFileDescriptor;
import android.print.PrintAttributes;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.io.OutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import org.json.JSONObject;

public final class MainActivity extends Activity {
    private static final String APP = "https://appassets.androidplatform.net/index.html";
    private static final int OPEN = 1, SAVE = 2;
    private WebView web;
    // The spooler may write again after preview, including after a file picker returns.
    private PrintDocumentAdapter reportAdapter() {
        PrintDocumentAdapter source = web.createPrintDocumentAdapter("Journal AVF — Consultation");
        return new PrintDocumentAdapter() {
            @Override public void onStart() { source.onStart(); }
            @Override public void onLayout(PrintAttributes oldAttrs, PrintAttributes newAttrs,
                    CancellationSignal signal, LayoutResultCallback callback, Bundle extras) {
                source.onLayout(oldAttrs, newAttrs, signal, callback, extras);
            }
            @Override public void onWrite(PageRange[] pages, ParcelFileDescriptor destination,
                    CancellationSignal signal, WriteResultCallback callback) {
                source.onWrite(pages, destination, signal, callback);
            }
            @Override public void onFinish() {
                source.onFinish();
                if (!isDestroyed()) web.evaluateJavascript("window.finishExport()", null);
            }
        };
    }

    private boolean pageReady;
    private ValueCallback<Uri[]> picker;
    private static final int MAX_UNITS = 33000000;
    // UTF-8 worst case, authentication tag, Base64 padding and JSON envelope.
    private static final int MAX_FILE = 4 * ((3 * MAX_UNITS + 16 + 2) / 3) + 256;
    private volatile boolean pendingBackup, picking;

    private File backupCache() { return new File(getCacheDir(), "pending-backup.avf"); }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        if (!supportedWebView()) {
            new android.app.AlertDialog.Builder(this).setTitle("Mise à jour nécessaire")
                    .setMessage("Mets à jour Android System WebView ou Chrome, puis rouvre Journal AVF.")
                    .setPositiveButton("Fermer", (dialog, id) -> finish()).setOnCancelListener(dialog -> finish()).show();
            return;
        }
        if (state != null) {
            pendingBackup = state.getBoolean("saving");
            picking = state.getBoolean("picking");
        } else backupCache().delete();
        getWindow().setStatusBarColor(Color.rgb(21,20,17));
        getWindow().setNavigationBarColor(Color.rgb(21,20,17));
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(21,20,17));
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        // The system picker grants read access only to the selected document.
        settings.setAllowContentAccess(true);
        settings.setBlockNetworkLoads(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView view, String url) {
                if (APP.equals(url)) { pageReady = true; openFromWidget(); }
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest request) { return true; }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest request) {
                // Serve the packaged document directly under its stable, secure origin.
                // Do not fall back to a real network request for any URL.
                if (request.isForMainFrame() && "GET".equals(request.getMethod()) && APP.equals(request.getUrl().toString())) {
                    try { return new WebResourceResponse("text/html", "UTF-8", getAssets().open("index.html")); }
                    catch (IOException ignored) { /* Fail closed below. */ }
                }
                return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", java.util.Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (picker != null) picker.onReceiveValue(null);
                picker = callback;
                picking = true;
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                try { startActivityForResult(intent, OPEN); }
                catch (RuntimeException e) { picker.onReceiveValue(null); picker = null; picking = false; status("Aucun sélecteur de fichiers disponible."); }
                return true;
            }
        });
        web.addJavascriptInterface(new Bridge(), "JournalAndroid");
        setContentView(web);
        web.loadUrl(APP);
    }

    @Override protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        if (pageReady) openFromWidget();
    }

    static final String START_CRISIS = "local.journalavf.action.START_CRISIS";
    // Set only by the non-exported CrisisStart; an intent from another app cannot set it.
    private static long crisisTap;

    static synchronized void requestCrisis(long at) { crisisTap = at; }

    private static synchronized long takeCrisis() { long at = crisisTap; crisisTap = 0; return at; }

    private void openFromWidget() {
        String action = getIntent().getAction();
        if (!JournalWidget.OPEN.equals(action) && !START_CRISIS.equals(action)) return;
        getIntent().setAction(Intent.ACTION_MAIN);
        long at = START_CRISIS.equals(action) ? takeCrisis() : 0;
        long age = System.currentTimeMillis() - at;
        if (at > 0 && age >= 0 && age < 60000) {
            web.evaluateJavascript("if (typeof window.startFromWidget === 'function') window.startFromWidget(" + at + ");"
                    + " else if (typeof window.openQuick === 'function') window.openQuick();", null);
        } else {
            web.evaluateJavascript("if (typeof window.openQuick === 'function') window.openQuick();", null);
        }
    }

    private static boolean supportedWebView() {
        PackageInfo info = WebView.getCurrentWebViewPackage();
        if (info == null || info.versionName == null) return false;
        try { return Integer.parseInt(info.versionName.split("\\.")[0]) >= 100; }
        catch (NumberFormatException e) { return false; }
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        state.putBoolean("saving", pendingBackup);
        state.putBoolean("picking", picking);
    }

    private void status(String message) {
        web.evaluateJavascript("window.backupResult(" + JSONObject.quote(message) + ")", null);
        Toast.makeText(this, message, Toast.LENGTH_LONG).show();
    }
    private final class Bridge {
        @JavascriptInterface public int pdfOptions() {
            return getSharedPreferences("avf-journal", MODE_PRIVATE).getInt("pdf-options", 1);
        }
        @JavascriptInterface public boolean savePdfOptions(int flags) {
            // Only layout, chart and calendar flags can persist.
            return flags >= 0 && flags <= 7 && getSharedPreferences("avf-journal", MODE_PRIVATE)
                    .edit().putInt("pdf-options", flags).commit();
        }
        @JavascriptInterface public String readJournal() {
            return getSharedPreferences("avf-journal", MODE_PRIVATE).getString("records", null);
        }
        @JavascriptInterface public boolean writeJournal(String json) {
            if (json == null || json.length() > MAX_UNITS) return false;
            SharedPreferences prefs = getSharedPreferences("avf-journal", MODE_PRIVATE);
            String previous = prefs.getString("records", null);
            if (prefs.edit().putString("records", json).commit()) return true;
            // commit() changes the in-memory copy even when the disk write fails.
            // Put the previous journal back so that later reads match the disk.
            prefs.edit().putString("records", previous).commit();
            return false;
        }
        @JavascriptInterface public void saveBackup(String name, String data) {
            // The WebView bridge serializes calls on its own thread.
            if (pendingBackup || picking) { runOnUiThread(() -> status("Une opération de fichier est déjà en cours.")); return; }
            if (data == null || data.isEmpty()) { runOnUiThread(() -> status("Sauvegarde vide.")); return; }
            if (data.length() > MAX_FILE) { runOnUiThread(() -> status("Sauvegarde trop volumineuse.")); return; }
            if (name == null || !name.matches("journal-avf-(?:secours-)?[0-9]{4}-[0-9]{2}-[0-9]{2}\\.avf")) {
                runOnUiThread(() -> status("Nom de sauvegarde invalide.")); return;
            }
            try (java.io.Writer writer = Files.newBufferedWriter(backupCache().toPath(), StandardCharsets.UTF_8)) {
                writer.write(data);
            } catch (IOException | RuntimeException e) {
                backupCache().delete();
                runOnUiThread(() -> status("Impossible de préparer la sauvegarde.")); return;
            }
            pendingBackup = true;
            runOnUiThread(() -> {
                Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                        .setType("application/octet-stream").putExtra(Intent.EXTRA_TITLE, name);
                try { startActivityForResult(intent, SAVE); }
                catch (RuntimeException e) { pendingBackup = false; backupCache().delete(); status("Impossible d’ouvrir le sélecteur de fichiers."); }
            });
        }
        @JavascriptInterface public void print() {
            runOnUiThread(() -> {
                try {
                    PrintManager manager = (PrintManager) getSystemService(PRINT_SERVICE);
                    PrintAttributes format = new PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4)
                            .setColorMode(PrintAttributes.COLOR_MODE_MONOCHROME).build();
                    manager.print("Journal AVF — Consultation", reportAdapter(), format);
                } catch (RuntimeException e) { web.evaluateJavascript("window.finishExport()", null); Toast.makeText(MainActivity.this, "Impression indisponible sur cet appareil.", Toast.LENGTH_LONG).show(); }
            });
        }
    }
    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        Uri uri = result == RESULT_OK && data != null ? data.getData() : null;
        if (web == null) return;
        if (request == OPEN && picking) {
            picking = false;
            if (picker != null) picker.onReceiveValue(uri != null && "content".equals(uri.getScheme()) ? new Uri[]{uri} : null);
            else if (uri != null) status("Restauration interrompue. Ouvre Sauvegardes et recommence.");
            picker = null;
        } else if (request == SAVE && pendingBackup) {
            pendingBackup = false;
            if (uri == null) { backupCache().delete(); status("Sauvegarde annulée."); return; }
            final File payload;
            try {
                payload = File.createTempFile("avf-", ".avf", getCacheDir());
                Files.move(backupCache().toPath(), payload.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            }
            catch (IOException e) { status("Sauvegarde interrompue. Recommence et n’utilise pas le fichier vide."); return; }
            finally { backupCache().delete(); }
            new Thread(() -> {
                boolean written = false;
                String message;
                try {
                    try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
                        if (out == null) throw new IOException("No output stream");
                        Files.copy(payload.toPath(), out);
                    }
                    written = true;
                    try (InputStream expected = Files.newInputStream(payload.toPath());
                         InputStream in = getContentResolver().openInputStream(uri)) {
                        if (in == null) throw new IOException("No input stream");
                        byte[] buffer = new byte[8192];
                        byte[] reference = new byte[buffer.length];
                        int count;
                        while ((count = in.read(buffer)) != -1) {
                            int offset = 0;
                            while (offset < count) {
                                int n = expected.read(reference, offset, count - offset);
                                if (n < 0) throw new IOException("Excess bytes");
                                offset += n;
                            }
                            for (int i = 0; i < count; i++)
                                if (reference[i] != buffer[i]) throw new IOException("Backup differs");
                        }
                        if (expected.read() != -1) throw new IOException("Incomplete backup");
                    }
                    message = "Sauvegarde chiffrée enregistrée et vérifiée.";
                } catch (IOException | RuntimeException e) {
                    message = written ? "Sauvegarde non vérifiée. Conserve ta copie précédente et réessaie dans un autre dossier."
                                      : "Impossible d’écrire la sauvegarde. Réessaie dans un autre dossier.";
                }
                payload.delete();
                final String resultMessage = message;
                runOnUiThread(() -> { if (!isDestroyed()) status(resultMessage); });
            }, "avf-backup").start();
        }
    }
    @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        web.evaluateJavascript("document.getElementById('home').hidden", value -> {
            if ("true".equals(value)) web.evaluateJavascript("document.getElementById('brand').click()", null);
            else finish();
        });
    }
}
