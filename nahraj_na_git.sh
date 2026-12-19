#!/usr/bin/env bash
# Nahraje Mazlíčka na GitHub a vydá novou verzi. APK sestaví GitHub.
set -e
cd "$(dirname "$0")"
REPO=krovak1/mazlicek
for p in git gh; do command -v $p >/dev/null || { echo "Chybí program $p. Na Fedoře: sudo dnf install git gh"; exit 1; }; done
gh auth status >/dev/null 2>&1 || gh auth login
gh auth setup-git
[ -f klic/mazlicek.b64 ] || { echo "Chybí složka klic s podpisovým klíčem."; exit 1; }
[ -d .git ] || git init -q -b main
git config user.name >/dev/null || git config user.name krovak1
git config user.email >/dev/null || git config user.email krovak1@users.noreply.github.com
if ! gh repo view $REPO >/dev/null 2>&1; then
  read -rp "Má být repozitář veřejný? [A/n] " v
  if [[ "$v" =~ ^[nN] ]]; then V=--private; else V=--public; fi
  gh repo create $REPO $V --description "Mazlíček – virtuální zvířátko pro děti bez reklam a sledování"
fi
git remote get-url origin >/dev/null 2>&1 || git remote add origin https://github.com/$REPO.git
gh secret set MAZLICEK_KLIC --repo $REPO < klic/mazlicek.b64
gh secret set MAZLICEK_HESLO --repo $REPO < klic/heslo.txt
if [ "$(gh repo view $REPO --json visibility -q .visibility)" = PRIVATE ]; then
  read -rp "Repozitář je teď soukromý. Přepnout na veřejný? [A/n] " v
  [[ "$v" =~ ^[nN] ]] || gh repo edit $REPO --visibility public --accept-visibility-change-consequences
fi
git fetch -q --tags origin || true
# první spuštění ze zipu: navázat na to, co už na GitHubu je
if ! git rev-parse -q --verify HEAD >/dev/null && git rev-parse -q --verify origin/main >/dev/null; then git reset -q origin/main; fi
posl=$(git tag -l 'v*' --sort=-v:refname | head -n1)
if [ -z "$posl" ]; then nova=1.0.0; else IFS=. read -r a b c <<< "${posl#v}"; nova="$a.$b.$((c+1))"; fi
# verze zapsaná v projektu má přednost, pokud ještě nevyšla
proj=$(sed -n "s/.*VERZE') ?: '\([0-9.]*\)'.*/\1/p" app/build.gradle)
if [ -n "$proj" ] && [ -z "$(git tag -l "v$proj")" ]; then nova=$proj; fi
read -rp "Číslo verze [$nova]: " x; nova=${x:-$nova}
git add -A
git diff --cached --quiet || git commit -qm "Mazlíček $nova"
git push -u origin main
git tag "v$nova"
git push origin "v$nova"
echo
echo "Hotovo. Za pár minut bude APK tady: https://github.com/$REPO/releases"
