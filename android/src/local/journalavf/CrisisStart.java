package local.journalavf;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;

/**
 * Invisible, non-exported trampoline for the crisis widget. Other apps cannot
 * start it, so only a tap on the widget can ask the app to record a start.
 * It notes the time of the tap before the WebView loads.
 */
public final class CrisisStart extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (state == null) {
            MainActivity.requestCrisis(System.currentTimeMillis());
            startActivity(new Intent(this, MainActivity.class).setAction(MainActivity.START_CRISIS)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP));
        }
        finish();
        overridePendingTransition(0, 0);
    }
}
