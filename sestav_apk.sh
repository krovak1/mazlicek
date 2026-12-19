#!/usr/bin/env bash
# Sestaví APK přímo na tomto počítači (potřebuje Javu 17 až 25 a Android SDK z Android Studia).
set -e
cd "$(dirname "$0")"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
[ -d "$ANDROID_HOME" ] || { echo "Nenašel jsem Android SDK. Buď nainstaluj Android Studio, nebo použij nahraj_na_git.sh (APK sestaví GitHub)."; exit 1; }
chmod +x gradlew
./gradlew --no-daemon :app:assembleRelease
cp app/build/outputs/apk/release/app-release.apk Mazlicek.apk
echo "Hotovo: $(pwd)/Mazlicek.apk"
