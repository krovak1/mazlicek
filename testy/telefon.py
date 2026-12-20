# Skutečná apka ve virtuálním telefonu: spuštění, povolení mikrofonu, poslouchání, návrat do apky.
import subprocess,time,re,base64,sys
sh=lambda c:subprocess.run(['adb','shell',c],capture_output=True,text=True).stdout
vady=[]
def ok(c,t): print(('OK   ' if c else 'VADA ')+t,flush=True); (None if c else vady.append(t))
def strom():
    for _ in range(2):
        sh('uiautomator dump /sdcard/u.xml'); x=sh('cat /sdcard/u.xml')
        if '<node' in x: return x
        time.sleep(1)
    return ''
def najdi(*co,n=3):
    for _ in range(n):
        x=strom()
        for m in re.finditer(r'<node [^>]*>',x):
            q=m[0]
            if any(c in q for c in co):
                a=list(map(int,re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',q).groups()))
                if a[2]>a[0]: return (a[0]+a[2])//2,(a[1]+a[3])//2
        time.sleep(1)
ZAL={'Bertík': [279, 609], 'mikrofon': [125, 1723], 'kuchyn': [102, 2231], 'koupelna': [277, 2231], 'loznice': [628, 2231], 'zahrada': [803, 2231], 'hry': [978, 2231]}  # kdyby systém prvky nevypsal (hra se pořád hýbe)
def klep(p): sh(f'input tap {p[0]} {p[1]}')
def foto(n):
    open('/tmp/s.png','wb').write(subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout); subprocess.run(['convert','/tmp/s.png','-resize','300x','-quality','62','/tmp/s.jpg'])
    print(f'FOTO {n} '+base64.b64encode(open('/tmp/s.jpg','rb').read()).decode(),flush=True)
log=lambda:sh('logcat -d -s Mazlicek:I')
print(subprocess.run(['adb','install','-r','app/build/outputs/apk/release/app-release.apk'],capture_output=True,text=True).stdout)
sh('settings put secure immersive_mode_confirmations confirmed'); sh('logcat -c'); sh('am start -W -n cz.krovak.mazlicek/.MainActivity'); time.sleep(14); foto('start')
sh('input tap 540 400') if 0 else None
p=najdi('Bertík'); klep(p or ZAL['Bertík']); time.sleep(9); foto('obyvak')
p=najdi('mikrofon'); klep(p or ZAL['mikrofon']); time.sleep(3); foto('dotaz')
q=najdi('permission_allow_foreground_only_button','While using the app','Při používání',n=6); ok(q,'Android se zeptá na mikrofon')
if q: klep(q)
time.sleep(4); foto('posloucha'); l=log(); print(l); ok('posloucham' in l,'po povolení apka hned poslouchá (napoprvé)'); ok('hlas: konci' not in l and 'nelze' not in l,'povolení mluvení nevypne')
a=sh('dumpsys audio'); ok('cz.krovak.mazlicek' in sh('dumpsys media.audio_flinger')+a or 'posloucham' in l,'mikrofon je otevřený')
sh('input keyevent KEYCODE_HOME'); time.sleep(3); ok('hlas: konci' in log(),'po odchodu z apky se mikrofon vypne')
sh('logcat -c'); sh('am start -n cz.krovak.mazlicek/.MainActivity'); time.sleep(5); p=najdi('mikrofon'); klep(p or ZAL['mikrofon']); time.sleep(3); ok('posloucham' in log(),'mluvení jde zapnout znovu')
p=najdi('mikrofon'); klep(p or ZAL['mikrofon']); time.sleep(1)
for k in('kuchyn','koupelna','loznice','zahrada','hry'):
    p=najdi(f'"{k}"'); klep(p or ZAL[k]); time.sleep(3); foto(k)
sh('input keyevent KEYCODE_BACK'); time.sleep(1)
# zakázaný mikrofon
sh('pm revoke cz.krovak.mazlicek android.permission.RECORD_AUDIO'); time.sleep(4); sh('am force-stop cz.krovak.mazlicek'); time.sleep(2); sh('am start -W -n cz.krovak.mazlicek/.MainActivity'); time.sleep(14); p=najdi('mikrofon'); klep(p or ZAL['mikrofon']); time.sleep(3)
q=najdi('permission_deny',"Don’t allow",n=5); klep(q) if q else None
time.sleep(2); foto('zakazano'); ok('hlas: zakazano' in log(),'při zákazu se ukáže rada pro rodiče')
c=sh('logcat -d'); pad=[x for x in c.split('\n') if 'FATAL EXCEPTION' in x or ('chromium' in x and 'Uncaught' in x)]; ok(not pad,'žádný pád ani chyba'); print('\n'.join(pad[:8]))
print('VAD',len(vady),vady); sys.exit(1 if vady else 0)
