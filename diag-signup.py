"""Diagnostik signup CapCut di Simular Box (bukan generator).

Run 5: klik JS chooser 'berhasil' tapi field email tidak pernah
muncul (0 input, 60 dtk). Script ini mencari tahu kenapa:
- berapa lama chooser muncul setelah goto
- apakah klik JS benar-benar memajukan halaman (input muncul?)
- kalau tidak, coba klik mouse beneran di tengah SPAN
Jalan di box: capcut-venv/bin/python diag-signup.py
"""
import time
from playwright.sync_api import sync_playwright

STEALTH_JS = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
Object.defineProperty(navigator, 'languages',
    {get: () => ['id-ID', 'id', 'en-US', 'en']});
window.chrome = { runtime: {} };
"""

FIND_SPAN = """() => {
    const s = [...document.querySelectorAll('span')]
        .find(e => (e.textContent || '').trim()
            === 'Lanjutkan dengan alamat email');
    return s ? 'found' : 'not-found';
}"""

CLICK_SPAN_JS = """() => {
    const s = [...document.querySelectorAll('span')]
        .find(e => (e.textContent || '').trim()
            === 'Lanjutkan dengan alamat email');
    const b = s.closest('button, a, [role="button"]');
    (b || s).click();
}"""

STATE_JS = """() => {
    const txt = document.body.innerText || '';
    return {
        url: location.href,
        title: document.title,
        chooserThere: txt.includes('Lanjutkan dengan alamat email'),
        inputs: [...document.querySelectorAll('input')]
            .map(x => ({type: x.type, ph: x.placeholder})),
        bodyStart: txt.slice(0, 600),
    };
}"""

SPAN_CENTER_JS = """() => {
    const s = [...document.querySelectorAll('span')]
        .find(e => (e.textContent || '').trim()
            === 'Lanjutkan dengan alamat email');
    if (!s) return null;
    const r = s.getBoundingClientRect();
    return {x: r.x + r.width / 2, y: r.y + r.height / 2};
}"""


def state(page):
    return page.evaluate(STATE_JS)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=False,
                                args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": 1366, "height": 768},
                              locale="id-ID", timezone_id="Asia/Jakarta")
    ctx.add_init_script(STEALTH_JS)
    page = ctx.new_page()
    t0 = time.time()
    page.goto("https://www.capcut.com/id-id/signup",
              wait_until="domcontentloaded", timeout=60000)
    print(f"[{time.time() - t0:.0f}s] goto done title={page.title()!r}",
          flush=True)
    clicked = False
    for _ in range(45):  # poll chooser sampai 90 dtk
        if page.evaluate(FIND_SPAN) == 'found':
            print(f"[{time.time() - t0:.0f}s] chooser SPAN found", flush=True)
            page.evaluate(CLICK_SPAN_JS)
            clicked = True
            print(f"[{time.time() - t0:.0f}s] JS clicked chooser", flush=True)
            break
        page.wait_for_timeout(2000)
    if not clicked:
        print("chooser never appeared in 90s", flush=True)
    else:
        for _ in range(6):  # observasi 30 dtk pasca klik JS
            page.wait_for_timeout(5000)
            st = state(page)
            print(f"[{time.time() - t0:.0f}s] OBS post-JS-click: {st}",
                  flush=True)
            if st['inputs']:
                break
        st = state(page)
        if not st['inputs'] and st['chooserThere']:
            print(f"[{time.time() - t0:.0f}s] JS click did NOT advance "
                  f"- trying REAL mouse click on SPAN center", flush=True)
            box = page.evaluate(SPAN_CENTER_JS)
            print(f"SPAN center: {box}", flush=True)
            if box:
                page.mouse.click(box['x'], box['y'])
                print(f"[{time.time() - t0:.0f}s] mouse clicked", flush=True)
                for _ in range(12):  # observasi 60 dtk pasca klik mouse
                    page.wait_for_timeout(5000)
                    st = state(page)
                    print(f"[{time.time() - t0:.0f}s] OBS post-mouse-click: "
                          f"{st}", flush=True)
                    if st['inputs']:
                        break
    page.screenshot(path="/workspace/diag-end.png")
    print("DONE", flush=True)
    browser.close()
