from playwright.sync_api import sync_playwright
import contextlib,sys
@contextlib.contextmanager
def hra(w=390,h=800,cas=None,stav=None,url=__import__('os').environ.get('HRA','file:///home/claude/v2/index.html'),clock=True):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/h.wav','--autoplay-policy=no-user-gesture-required'])
        g=b.new_page(viewport={'width':w,'height':h},has_touch=True); g.chyby=[]
        g.on('pageerror',lambda e:(g.chyby.append(str(e)),print('CHYBA',e,(e.stack or '')[:300]))); g.on('requestfailed',lambda r:print('CHYBI',r.url[-60:]))
        if stav: g.add_init_script("if(!localStorage.mazlicek1)localStorage.mazlicek1=%r"%stav)
        g.goto(url)
        g.wait_for_function("document.querySelector('#nacita').hidden",timeout=60000)
        if cas: g.evaluate(f"CAS={cas}")
        yield g
        b.close()
