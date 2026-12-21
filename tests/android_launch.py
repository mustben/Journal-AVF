"""Test a disposable Android emulator exposing WebView DevTools; requires websockets."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.request import urlopen
from websockets.sync.client import connect

READY = "document.getElementById('start')?.textContent || ''"


def evaluate(ws, expression):
    ws.send(json.dumps({'id': 1, 'method': 'Runtime.evaluate', 'params': {
        'expression': expression, 'returnByValue': True, 'awaitPromise': True}}))
    while True:
        msg = json.loads(ws.recv(timeout=60))
        if msg.get('id') == 1:
            if 'error' in msg or 'exceptionDetails' in msg['result']:
                raise AssertionError(str(msg)[:1000])
            return msg['result']['result'].get('value')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--adb', required=True)
    p.add_argument('--serial', required=True)
    p.add_argument('--apk', type=Path, required=True)
    p.add_argument('--upgrade-from', type=Path, help='Reinstall this older APK on the disposable emulator first.')
    p.add_argument('--v3', action='store_true', help='Verify widget routing and start Android’s PDF print flow.')
    p.add_argument('--v4', action='store_true', help='Run calendar, reporting and open entry tests on disposable data.')
    p.add_argument('--v5', action='store_true', help='Verify treatments, reporting and persistence.')
    p.add_argument('--v6', action='store_true', help='Check appointments, privacy and merge decisions.')
    p.add_argument('--v7', action='store_true', help='Exercise treatment tags with a 0.6.0 or newer source.')
    p.add_argument('--critical', action='store_true', help='Exercise 0.7.1 safeguards with synthetic data.')
    p.add_argument('--history', action='store_true', help='Check history batches of 30 and journal limits.')
    p.add_argument('--details', action='store_true', help='Check dose duplicates, archived pins, restore choices, travel and drafts kept by widgets.')
    p.add_argument('--navigation', action='store_true', help='Check swipes between screens and the portrait lock.')
    p.add_argument('--widget-crisis', action='store_true', help='Check the “Crise en cours” widget (uses adb root when available).')
    args = p.parse_args()
    if not re.fullmatch(r'emulator-\d+', args.serial):
        p.error('Only use on a dedicated, disposable emulator.')
    pkg = 'local.journalavf'
    def adb(*cmd):
        return subprocess.check_output([args.adb, '-s', args.serial, *cmd], encoding='utf-8', errors='replace', timeout=40)
    def launch(expected, body=None):
        adb('shell', 'am', 'start', '-W', '-n', pkg+'/'+pkg+'.MainActivity')
        target = ''
        for _ in range(25):
            try:
                pid = adb('shell', 'pidof', pkg).strip()
                if 'webview_devtools_remote_'+pid not in adb('shell', 'cat', '/proc/net/unix'):
                    continue
                port = adb('forward', 'tcp:0', 'localabstract:webview_devtools_remote_'+pid).strip()
                try:
                    with urlopen(f'http://127.0.0.1:{port}/json/list', timeout=2) as res:
                        pages = json.load(res)
                    if not pages:
                        continue
                    with connect(pages[0]['webSocketDebuggerUrl'], open_timeout=2) as ws:
                        value = evaluate(ws, READY)
                        err = evaluate(ws, "({title:document.title,error:(document.body?.innerText.match(/(?:net::)?ERR_[A-Z_]+/)||[])[0]})")
                        target = f'{value!r} {err!r}'
                        if 'ERR_' in target or 'Webpage not available' in target:
                            break
                        if expected in value:
                            if body:
                                evaluate(ws, "window.__avfDisposable=true")
                                body(ws)
                            return
                finally:
                    adb('forward', '--remove', 'tcp:'+port)
            except (OSError, subprocess.CalledProcessError):
                pass
            finally:
                time.sleep(0.35)
        raise AssertionError(f'Expected {expected!r}; WebView: {target}')
    def start(ws):
        assert evaluate(ws,'isSecureContext && Boolean(crypto.subtle)')
        assert evaluate(ws,"(async()=>{await document.getElementById('start').onclick();return "+READY+";})()") == 'Terminer la crise'
        if args.v7:
            assert evaluate(ws, "commit(records,calmDays,{library:['Bravo','Alpha','Fond'].map((name,i)=>({name,id:'fav'+i,kind:i===2?'Fond':'Crise',archived:false})),doses:[]})")
    if args.upgrade_from and f'package:{pkg}' in adb('shell', 'pm', 'list', 'packages', pkg).splitlines():
        print(adb('uninstall', pkg).strip())
    print(adb('install', '-r', str(args.upgrade_from or args.apk)).strip())
    print(adb('shell', 'pm', 'clear', pkg).strip())
    launch('Crise en cours', start)
    print('Main screen rendered; secure origin and quick entry verified', flush=True)
    adb('shell', 'am', 'force-stop', pkg)
    launch('Terminer la crise')
    print('Active attack persisted after a force-stop', flush=True)
    if args.upgrade_from:
        def verify_upgrade(ws):
            assert evaluate(ws,"document.getElementById('week-count').textContent") == '1'
            installed = re.search(r'versionName=(\S+)', adb('shell', 'dumpsys', 'package', pkg)).group(1)
            assert evaluate(ws,"document.getElementById('app-version').textContent") == 'Journal AVF · version '+installed
            if args.v7:
                assert evaluate(ws,"treatments.library.length===3 && records.length===1")
            else:
                assert evaluate(ws,"JSON.parse(JournalAndroid.readJournal()).length") == 1
        print(adb('install', '-r', str(args.apk)).strip())
        launch('Terminer la crise', verify_upgrade)
        print('Existing entry preserved by in-place update and shown in the new dashboard', flush=True)
    if args.v7:
        def verify_tags(ws):
            script = Path(__file__).with_name('tags.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyTags()')
        launch('Terminer la crise', verify_tags)
        adb('shell', 'am', 'force-stop', pkg)
        def tags_reload(ws):
            assert evaluate(ws, "treatments.doses.length===2 && orderedLibrary()[0].pin===1 && !!document.querySelector('#live-tags .picked')")
            assert evaluate(ws, "commit(records,calmDays,{library:[],doses:[]})")
        launch('Terminer la crise', tags_reload)
        print('Treatment tags, drafts, repeated doses, undo, ranking and persistence verified', flush=True)
    if args.v4:
        def verify_v4(ws):
            script = Path(__file__).with_name('calendar.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyV4()')
        launch('Terminer la crise', verify_v4)
        print('Calendar, ranges, missing end time and coverage verified', flush=True)
    if args.v5:
        def verify_v5(ws):
            script = Path(__file__).with_name('treatments.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyTreatments()')
        launch('Terminer la crise', verify_v5)
        adb('shell', 'am', 'force-stop', pkg)
        def verify_reload(ws):
            assert evaluate(ws, "treatments.doses.length===2 && treatments.library[0].archived && current().id===treatments.doses[0].link")
            assert evaluate(ws, "commit(records,calmDays,{library:[],doses:[]})")
        launch('Terminer la crise', verify_reload)
        print('Treatments, backup, reporting and reload verified', flush=True)
    if args.v6:
        def verify_v6(ws):
            script = Path(__file__).with_name('visits.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyVisits()')
        launch('Terminer la crise', verify_v6)
        adb('shell', 'am', 'force-stop', pkg)
        def verify_book(ws):
            assert evaluate(ws, "visits.length===1 && visits[0].title==='Test futur'")
            assert evaluate(ws, "commit(records,calmDays,treatments,[])")
        launch('Terminer la crise', verify_book)
        print('Visit persistence, PDF options, conflict resolution and cancellation verified', flush=True)
    if args.critical:
        def critical(ws):
            script = Path(__file__).with_name('critical.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyCritical()')
            original.append(evaluate(ws, 'JournalAndroid.readJournal()'))
            assert evaluate(ws, """JournalAndroid.writeJournal('{illisible')""")
        original = []
        launch('Terminer la crise', critical)
        adb('shell', 'am', 'force-stop', pkg)
        def rescue(ws):
            assert evaluate(ws, """blocked && snapshot==='{illisible' && !document.getElementById('rescue-link').disabled""")
            assert not evaluate(ws, 'commit([])')
            assert evaluate(ws, "JournalAndroid.readJournal()==='{illisible'")
            assert evaluate(ws, 'JournalAndroid.writeJournal('+json.dumps(original[0])+')')
        launch('Crise en cours', rescue)
        adb('shell', 'am', 'force-stop', pkg)
        launch('Terminer la crise')
        print('Critical safeguards and recovery verified', flush=True)
    if args.history:
        def verify_history(ws):
            before = evaluate(ws, 'JournalAndroid.readJournal()')
            script = Path(__file__).with_name('history.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyHistory()')
            assert evaluate(ws, 'JournalAndroid.writeJournal('+json.dumps(before)+')')
        launch('Terminer la crise', verify_history)
        adb('shell', 'am', 'force-stop', pkg)
        launch('Terminer la crise')
        print('History batches, 90 % warning and explicit limit verified', flush=True)
    if args.details:
        def verify_details(ws):
            before = evaluate(ws, 'JournalAndroid.readJournal()')
            for name, call in (('details.js', 'verifyDetails()'), ('widget.js', 'verifyWidget()')):
                script = Path(__file__).with_name(name).read_text(encoding='utf-8')
                assert evaluate(ws, script + '\n' + call)
            assert evaluate(ws, 'JournalAndroid.writeJournal('+json.dumps(before)+')')
        launch('Terminer la crise', verify_details)
        adb('shell', 'am', 'force-stop', pkg)
        launch('Terminer la crise')
        print('Dose duplicates, archived pins, restore choice, travel and drafts kept by widgets verified', flush=True)
    if args.navigation:
        def verify_navigation(ws):
            script = Path(__file__).with_name('navigation.js').read_text(encoding='utf-8')
            assert evaluate(ws, script + '\nverifyNavigation()')
            width, height = map(int, re.search(r'(\d+)x(\d+)', adb('shell', 'wm', 'size').splitlines()[-1]).groups())
            def drag(start, end, shown, slope=0):
                adb('shell', 'input', 'swipe', *(str(int(v)) for v in (width*start, height*.4, width*end, height*(.4+slope), 200)))
                time.sleep(.5)
                assert evaluate(ws, f"!document.getElementById('{shown}').hidden"), f'Swipe did not show {shown}'
            evaluate(ws, "home()")
            drag(.8, .2, 'dates')
            drag(.8, .2, 'meds')
            drag(.2, .8, 'dates')
            drag(.2, .8, 'home')
            drag(.8, .2, 'dates', slope=.08)  # a thumb never moves perfectly straight
            drag(.2, .8, 'home', slope=-.08)
            # Slow and short: the screen follows the finger, then comes back.
            adb('shell', 'input', 'swipe', *(str(int(v)) for v in (width*.5, height*.4, width*.35, height*.4, 900)))
            time.sleep(.5)
            assert evaluate(ws, "!slide && !document.getElementById('home').hidden && document.getElementById('dates').hidden"), 'Abandoned swipe changed the screen'
            try:
                adb('shell', 'settings', 'put', 'system', 'accelerometer_rotation', '0')
                adb('shell', 'settings', 'put', 'system', 'user_rotation', '1')
                time.sleep(2)
                assert evaluate(ws, 'innerHeight > innerWidth'), 'The app followed the landscape rotation'
            finally:
                adb('shell', 'settings', 'put', 'system', 'user_rotation', '0')
        launch('Terminer la crise', verify_navigation)
        print('Swipes between screens and portrait lock verified', flush=True)
    if args.v3:
        assert f'{pkg}/{pkg}.JournalWidget' in adb('shell', 'dumpsys', 'appwidget'), 'Widget not registered'
        def consult_and_widget(ws):
            assert evaluate(ws,"document.getElementById('consult').click(); !document.getElementById('report').hidden")
            adb('shell','am','start','-W','-a','local.journalavf.action.OPEN_WIDGET','-n',pkg+'/'+pkg+'.MainActivity')
            time.sleep(.5)
            assert evaluate(ws,"!document.getElementById('home').hidden && document.activeElement.id === 'start'")
            assert evaluate(ws,"JSON.parse(JournalAndroid.readJournal()).length") == 1, 'Widget changed journal data'
            assert evaluate(ws,"document.getElementById('consult').click(); document.getElementById('total').textContent") == '1'
            evaluate(ws,"document.getElementById('pdf-tab').click(); document.getElementById('detail-toggle').click(); document.getElementById('print').click(); true")
        launch('Terminer la crise', consult_and_widget)
        print('Widget registered and shortcut tested; Android print preview requested', flush=True)
    if args.widget_crisis:
        assert f'{pkg}/{pkg}.CrisisWidget' in adb('shell', 'dumpsys', 'appwidget'), 'Crisis widget not registered'
        main_activity, trampoline = pkg+'/'+pkg+'.MainActivity', pkg+'/'+pkg+'.CrisisStart'
        def count(ws):
            return evaluate(ws, "parseJournal(JSON.parse(JournalAndroid.readJournal())).records.length")
        saved = []
        def outside_app(ws):
            saved.append(evaluate(ws, 'JournalAndroid.readJournal()'))
            assert evaluate(ws, 'commit([])')
            # Another app can reach the exported MainActivity, but not record a crisis through it.
            adb('shell', 'am', 'start', '-W', '-a', 'local.journalavf.action.START_CRISIS', '-n', main_activity)
            time.sleep(.8)
            assert count(ws) == 0, 'An outside intent recorded a crisis'
            assert evaluate(ws, "!document.getElementById('home').hidden && document.activeElement.id === 'start'")
            denied = subprocess.run([args.adb, '-s', args.serial, 'shell', 'am', 'start', '-n', trampoline],
                                    capture_output=True, encoding='utf-8', errors='replace', timeout=40)
            assert count(ws) == 0 and ('Permission Denial' in denied.stdout + denied.stderr or 'not exported' in denied.stdout + denied.stderr), \
                'The widget trampoline must not be exported'
        launch('Terminer la crise', outside_app)
        rooted = 'cannot run as root' not in subprocess.run([args.adb, '-s', args.serial, 'root'], capture_output=True,
                                                             encoding='utf-8', errors='replace', timeout=40).stdout
        if rooted:
            adb('wait-for-device')
            time.sleep(2)
        def tap(ws):
            if rooted:
                adb('shell', 'am', 'start', '-W', '-n', trampoline)
            else:
                evaluate(ws, 'startFromWidget(Date.now())')
            time.sleep(1.2)
        def widget_start(ws):
            evaluate(ws, "document.getElementById('consult').click()")
            t0 = evaluate(ws, 'Date.now()')
            tap(ws)
            assert count(ws) == 1 and evaluate(ws, 'current() !== undefined'), 'Widget did not start a crisis'
            assert abs(evaluate(ws, 'current().start') - t0) < 5000, 'Start time is not the time of the tap'
            assert evaluate(ws, "!document.getElementById('home').hidden && !document.getElementById('undo').hidden")
            before = evaluate(ws, 'JournalAndroid.readJournal()')
            tap(ws)
            assert evaluate(ws, 'JournalAndroid.readJournal()') == before, 'A second tap changed the journal'
            assert evaluate(ws, "document.getElementById('status').textContent.includes('déjà en cours')")
            assert evaluate(ws, "commit([])")
            tap(ws)
            assert count(ws) == 1
            evaluate(ws, "document.getElementById('undo').click()")
            time.sleep(.5)
            assert count(ws) == 0, 'Undo did not remove the widget crisis'
            tap(ws)
            assert count(ws) == 1
        launch('Crise en cours', widget_start)
        adb('shell', 'am', 'force-stop', pkg)
        def no_replay(ws):
            time.sleep(1)
            assert count(ws) == 1, 'Relaunch replayed the widget action'
            assert evaluate(ws, 'JournalAndroid.writeJournal('+json.dumps(saved[0])+')')
        launch('Terminer la crise', no_replay)
        if rooted:
            subprocess.run([args.adb, '-s', args.serial, 'unroot'], capture_output=True, timeout=40)
        print('Crisis widget registered; outside intents refused; start, second tap, undo and relaunch verified'
              + ('' if rooted else ' (trampoline not started: adb root unavailable)'), flush=True)


if __name__ == '__main__':
    main()
