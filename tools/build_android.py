"""Compile an offline APK with a JDK and Android SDK, no Gradle required."""
import argparse
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--sdk', default=os.environ.get('ANDROID_HOME'))
    cli.add_argument('--java', default=os.environ.get('JAVA_HOME'))
    cli.add_argument('--key-dir', type=Path, default=Path.home()/'.journal-avf-signing')
    cli.add_argument('--create-key', action='store_true', help='Create a new signing identity only for a new installation.')
    args = cli.parse_args()
    if not (args.sdk and args.java):
        cli.error('Provide --sdk and --java (or ANDROID_HOME and JAVA_HOME).')
    args.key_dir = args.key_dir.resolve()
    if args.key_dir.is_relative_to(ROOT):
        cli.error('The signing key must stay outside the Git repository.')
    store, password = args.key_dir/'release.p12', args.key_dir/'release.pass'
    if store.exists() != password.exists():
        cli.error('Signing credentials are incomplete. Restore the existing key and password.')
    if not password.exists() and not args.create_key:
        cli.error('Missing signing key. Restore the original credentials or use --create-key for a new installation.')
    sdk, jdk = Path(args.sdk).resolve(), Path(args.java).resolve()
    suffix = '.exe' if os.name == 'nt' else ''
    batch = '.bat' if os.name == 'nt' else ''
    bt = sdk/'build-tools'/'35.0.0'
    jar = sdk/'platforms'/'android-35'/'android.jar'
    env = {**os.environ, 'JAVA_HOME':str(jdk)}
    def run(*cmd):
        subprocess.run([str(x) for x in cmd], cwd=ROOT, env=env, check=True)
    build, dist = ROOT/'build', ROOT/'dist'
    for sub in ('classes','dex','assets','generated'):
        (build/sub).mkdir(parents=True, exist_ok=True)
    dist.mkdir(exist_ok=True)
    resources, unsigned, aligned = (build/x for x in ('resources.zip','unsigned.apk','aligned.apk'))
    version = re.search(r'android:versionName="([^"]+)"', (ROOT/'android/AndroidManifest.xml').read_text(encoding='utf-8')).group(1)
    if f'id="app-version">Journal AVF · version {version}<' not in (ROOT/'app/index.html').read_text(encoding='utf-8'):
        cli.error(f'app/index.html must show version {version} in #app-version, like the manifest.')
    shutil.copyfile(ROOT/'app/index.html', build/'assets/index.html')
    run(bt/('aapt2'+suffix),'compile','--dir',ROOT/'android/res','-o',resources)
    run(bt/('aapt2'+suffix),'link','-o',unsigned,'-I',jar,'--manifest',ROOT/'android/AndroidManifest.xml','-A',build/'assets','--java',build/'generated',resources)
    source=[*sorted((ROOT/'android/src').rglob('*.java')),*sorted((build/'generated').rglob('*.java'))]
    run(jdk/'bin'/('javac'+suffix),'-encoding','UTF-8','--release','8','-classpath',jar,'-d',build/'classes',*source)
    run(bt/('d8'+batch),'--min-api','26','--lib',jar,'--output',build/'dex',*sorted((build/'classes').rglob('*.class')))
    with zipfile.ZipFile(unsigned,'a',compression=zipfile.ZIP_DEFLATED) as z:
        for dex in sorted((build/'dex').glob('classes*.dex')):
            z.write(dex,dex.name)
    run(bt/('zipalign'+suffix),'-f','4',unsigned,aligned)
    if not password.exists():
        args.key_dir.mkdir(mode=0o700,parents=True,exist_ok=True)
        with password.open('x',encoding='ascii') as f:
            f.write(secrets.token_urlsafe(32))
        env['AVF_KEY_PASS'] = password.read_text(encoding='ascii')
        run(jdk/'bin'/('keytool'+suffix),'-genkeypair','-keystore',store,'-storetype','PKCS12','-alias','journal-avf','-storepass:env','AVF_KEY_PASS','-keyalg','RSA','-keysize','3072','-validity','10000','-dname','CN=Journal AVF','-noprompt')
    env['AVF_KEY_PASS'] = password.read_text(encoding='ascii')
    apk = dist/'Journal-AVF.apk'
    run(bt/('apksigner'+batch),'sign','--ks',store,'--ks-key-alias','journal-avf','--ks-pass','env:AVF_KEY_PASS','--out',apk,aligned)
    run(bt/('apksigner'+batch),'verify','--verbose',apk)
    run(bt/('zipalign'+suffix),'-c','4',apk)
    print(apk)

if __name__ == '__main__':
    main()
