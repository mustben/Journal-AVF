package local.journalavf;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

/** A static launcher shortcut; never reads the journal or records on its own. */
public final class JournalWidget extends AppWidgetProvider {
    static final String OPEN = "local.journalavf.action.OPEN_WIDGET";

    @Override public void onUpdate(Context context, AppWidgetManager manager, int[] ids) {
        Intent open = new Intent(context, MainActivity.class).setAction(OPEN)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent target = PendingIntent.getActivity(context, 1, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        for (int id : ids) {
            RemoteViews view = new RemoteViews(context.getPackageName(), R.layout.journal_widget);
            view.setOnClickPendingIntent(R.id.open_journal, target);
            manager.updateAppWidget(id, view);
        }
    }
}
