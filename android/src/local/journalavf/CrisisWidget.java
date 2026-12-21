package local.journalavf;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

/**
 * A static "crisis in progress" button. It never reads or writes the journal:
 * it only opens {@link CrisisStart}, and the app records the start itself.
 */
public final class CrisisWidget extends AppWidgetProvider {
    @Override public void onUpdate(Context context, AppWidgetManager manager, int[] ids) {
        Intent start = new Intent(context, CrisisStart.class)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_NO_ANIMATION);
        PendingIntent target = PendingIntent.getActivity(context, 2, start,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        for (int id : ids) {
            RemoteViews view = new RemoteViews(context.getPackageName(), R.layout.crisis_widget);
            view.setOnClickPendingIntent(R.id.start_crisis, target);
            manager.updateAppWidget(id, view);
        }
    }
}
