#!/usr/bin/env bash
set -euo pipefail
cd StillOS
bash tests/run.sh
java tests/ParseSources.java
SDK="$ANDROID_HOME"
BT="$SDK/build-tools/35.0.0"
JAR="$SDK/platforms/android-35/android.jar"
mkdir -p out/gen out/classes out/dex dist
"$BT/aapt2" compile --dir app/src/main/res -o out/resources.zip
python3 - <<'PY'
from pathlib import Path
p=Path('app/src/main/AndroidManifest.xml')
s=p.read_text().replace('<manifest ', '<manifest package="com.stillos.launcher" ',1)
Path('out/AndroidManifest.xml').write_text(s)
PY
"$BT/aapt2" link -I "$JAR" --manifest out/AndroidManifest.xml --java out/gen --min-sdk-version 31 --target-sdk-version 35 --version-code 10 --version-name 1.0.0 --debug-mode -o out/unsigned.apk out/resources.zip
find app/src/main/java out/gen -name '*.java' > out/sources.txt
javac -encoding UTF-8 -source 17 -target 17 -cp "$JAR" -d out/classes @out/sources.txt
jar cf out/classes.jar -C out/classes .
"$BT/d8" --min-api 31 --lib "$JAR" --output out/dex out/classes.jar
(cd out/dex && zip -q -j ../unsigned.apk classes*.dex)
"$BT/zipalign" -f 4 out/unsigned.apk out/aligned.apk
keytool -genkeypair -keystore out/debug.jks -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname 'CN=Android Debug,O=Android,C=US' -noprompt
"$BT/apksigner" sign --ks out/debug.jks --ks-pass pass:android --key-pass pass:android --out dist/Still-OS-v1.0.0.apk out/aligned.apk
"$BT/apksigner" verify --verbose --print-certs dist/Still-OS-v1.0.0.apk
"$BT/aapt" dump badging dist/Still-OS-v1.0.0.apk
(cd dist && sha256sum *.apk > SHA256SUMS.txt)
