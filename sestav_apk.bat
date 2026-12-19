@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
if "%ANDROID_HOME%"=="" set "ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk"
if not exist "%ANDROID_HOME%" (echo Nenašel jsem Android SDK. Nainstaluj Android Studio, nebo použij nahraj_na_git.bat. & pause & exit /b 1)
call gradlew.bat --no-daemon :app:assembleRelease || (pause & exit /b 1)
copy /y app\build\outputs\apk\release\app-release.apk Mazlicek.apk >nul
echo Hotovo: %cd%\Mazlicek.apk
pause
