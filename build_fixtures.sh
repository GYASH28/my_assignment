#!/usr/bin/env bash
set -euo pipefail
BT="$ANDROID_HOME/build-tools/35.0.0"
JAR="$ANDROID_HOME/platforms/android-35/android.jar"
mkdir -p qa-fixtures
for spec in 'com.google.android.youtube.tv:QA YouTube:youtube' 'com.instagram.lite:QA Instagram:instagram'; do
  IFS=: read -r pkg label id <<< "$spec"
  work="$(mktemp -d)"
  mkdir -p "$work/classes" "$work/dex"
  cat > "$work/AndroidManifest.xml" <<EOF
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="$pkg"><application android:label="$label" android:testOnly="true" android:theme="@android:style/Theme.Material.NoActionBar"><activity android:name="com.stillos.fixture.TestActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>
EOF
  cat > "$work/TestActivity.java" <<EOF
package com.stillos.fixture;
public final class TestActivity extends android.app.Activity {
 @Override public void onCreate(android.os.Bundle b){super.onCreate(b);android.widget.TextView t=new android.widget.TextView(this);t.setText("$label fixture opened");t.setTextSize(24);t.setGravity(android.view.Gravity.CENTER);setContentView(t);}
}
EOF
  "$BT/aapt2" link -I "$JAR" --manifest "$work/AndroidManifest.xml" --min-sdk-version 31 --target-sdk-version 35 -o "$work/unsigned.apk"
  javac -source 17 -target 17 -cp "$JAR" -d "$work/classes" "$work/TestActivity.java"
  jar cf "$work/classes.jar" -C "$work/classes" .
  "$BT/d8" --min-api 31 --lib "$JAR" --output "$work/dex" "$work/classes.jar"
  (cd "$work/dex" && zip -q -j ../unsigned.apk classes*.dex)
  "$BT/zipalign" -f 4 "$work/unsigned.apk" "$work/aligned.apk"
  "$BT/apksigner" sign --ks StillOS/out/debug.jks --ks-pass pass:android --key-pass pass:android --out "qa-fixtures/$id.apk" "$work/aligned.apk"
  rm -rf "$work"
done
