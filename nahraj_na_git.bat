@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set REPO=krovak1/mazlicek
where git >nul 2>nul || (echo Chybí git. Nainstaluj: winget install Git.Git & pause & exit /b 1)
where gh >nul 2>nul || (echo Chybí GitHub CLI. Nainstaluj: winget install GitHub.cli & pause & exit /b 1)
gh auth status >nul 2>nul || gh auth login
gh auth setup-git
if not exist klic\mazlicek.b64 (echo Chybí složka klic s podpisovým klíčem. & pause & exit /b 1)
if not exist .git git init -q -b main
git config user.name >nul || git config user.name krovak1
git config user.email >nul || git config user.email krovak1@users.noreply.github.com
gh repo view %REPO% >nul 2>nul && goto mame
set X=
set V=--public
set /p X="Má být repozitář veřejný? [A/n] "
if /i "%X%"=="n" set V=--private
gh repo create %REPO% %V% --description "Mazlicek - virtualni zviratko pro deti bez reklam a sledovani" || goto chyba
:mame
git remote get-url origin >nul 2>nul || git remote add origin https://github.com/%REPO%.git
gh secret set MAZLICEK_KLIC --repo %REPO% < klic\mazlicek.b64 || goto chyba
gh secret set MAZLICEK_HESLO --repo %REPO% < klic\heslo.txt || goto chyba
set VIS=
for /f %%v in ('gh repo view %REPO% --json visibility -q .visibility') do set VIS=%%v
if not "%VIS%"=="PRIVATE" goto verejny
set X=
set /p X="Repozitář je teď soukromý. Přepnout na veřejný? [A/n] "
if /i "%X%"=="n" goto verejny
gh repo edit %REPO% --visibility public --accept-visibility-change-consequences || goto chyba
:verejny
git fetch -q --tags origin
git rev-parse -q --verify HEAD >nul 2>nul && goto navazano
git rev-parse -q --verify origin/main >nul 2>nul && git reset -q origin/main
:navazano
set NOVA=1.0.0
for /f "tokens=1-3 delims=v." %%a in ('git tag -l "v*" --sort^=v:refname') do call :dalsi %%a %%b %%c
rem verze zapsana v projektu ma prednost, pokud jeste nevysla
set PROJ=
for /f "tokens=4 delims='" %%p in ('findstr /c:"VERZE" app\build.gradle') do set PROJ=%%p
if not "%PROJ%"=="" git rev-parse -q --verify "refs/tags/v%PROJ%" >nul 2>nul || set NOVA=%PROJ%
set Y=
set /p Y="Číslo verze [%NOVA%]: "
if not "%Y%"=="" set NOVA=%Y%
git add -A
git diff --cached --quiet || git commit -qm "Mazlicek %NOVA%"
git push -u origin main || goto chyba
git tag "v%NOVA%" || goto chyba
git push origin "v%NOVA%" || goto chyba
echo.
echo Hotovo. Za pár minut bude APK tady: https://github.com/%REPO%/releases
pause
exit /b 0
:dalsi
set /a C=%3+1
set NOVA=%1.%2.%C%
exit /b 0
:chyba
echo.
echo Něco se nepovedlo, podívej se na hlášku výše.
pause
exit /b 1
