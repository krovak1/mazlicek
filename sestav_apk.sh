#!/usr/bin/env bash
# Sestaví APK přímo na tomto počítači (potřebuje Javu 17 až 25 a Android SDK z Android Studia).
set -e
cd "$(dirname "$0")"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
[ -d "$ANDROID_HOME" ] || { echo "Nenašel jsem Android SDK. Buď nainstaluj Android Studio, nebo použij nahraj_na_git.sh (APK sestaví GitHub)."; exit 1; }
# Najít Javu s překladačem (javac). Samotná Java na spouštění nestačí.
if [ ! -x "${JAVA_HOME:-/neni}/bin/javac" ]; then
  unset JAVA_HOME
  cesta=$(command -v javac || true)
  [ -n "$cesta" ] && cesta=$(dirname "$(dirname "$(readlink -f "$cesta")")")
  for d in "$cesta" /usr/lib/jvm/* "$HOME/android-studio/jbr" /opt/android-studio/jbr /usr/local/android-studio/jbr "$HOME"/.local/share/JetBrains/Toolbox/apps/android-studio*/jbr; do
    if [ -n "$d" ] && [ -x "$d/bin/javac" ]; then export JAVA_HOME="$d"; break; fi
  done
fi
if [ -z "${JAVA_HOME:-}" ]; then
  echo "Chybí překladač Javy (javac). Nainstaluj ho a spusť skript znovu:"
  echo "  Fedora:        sudo dnf install java-devel"
  echo "  Ubuntu/Debian: sudo apt install default-jdk"
  exit 1
fi
echo "Java: $JAVA_HOME"
chmod +x gradlew
./gradlew --no-daemon :app:assembleRelease
cp app/build/outputs/apk/release/app-release.apk Mazlicek.apk
echo "Hotovo: $(pwd)/Mazlicek.apk"
