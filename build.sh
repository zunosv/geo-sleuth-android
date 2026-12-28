#!/bin/bash
set -euo pipefail
bt=${BT:-$ANDROID_HOME/build-tools/35.0.0}
sdk=${SDK:-$ANDROID_HOME/platforms/android-35/android.jar}
mkdir -p out/classes assets
python3 prepare.py
if [ ! -f out/ecj.jar ]; then
 curl --retry 3 -fsSL https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.39.0/ecj-3.39.0.jar -o out/ecj.jar
fi
echo '01f5a92ac19bb2b3bf85e295a68f2c73c264369109158b566ce9b490af982948  out/ecj.jar' | sha256sum -c -
"$bt/aapt2" compile --dir res -o out/res.zip
"$bt/aapt2" link -I "$sdk" -A assets --manifest AndroidManifest.xml -o out/base.apk out/res.zip
java -jar out/ecj.jar -8 -encoding UTF-8 -bootclasspath "$sdk:$bt/core-lambda-stubs.jar" -d out/classes *.java
"$bt/d8" --min-api 29 --lib "$sdk" --output out $(find out/classes -name '*.class')
(cd out && zip -q base.apk classes.dex)
"$bt/zipalign" -f 4 out/base.apk out/aligned.apk
ks=${KEYSTORE:-out/test.p12}
if [ ! -f "$ks" ]; then
 openssl rand -hex 24 > out/password
 keytool -genkeypair -keystore "$ks" -storepass:file out/password -alias geo -keyalg RSA -validity 10000 -dname CN=GeoTest
fi
"$bt/apksigner" sign --ks "$ks" --ks-pass file:${PASSWORD_FILE:-out/password} --out out/GeoSleuthSV.apk out/aligned.apk
"$bt/apksigner" verify --verbose out/GeoSleuthSV.apk
