"""capcut_pc.py — GENERATOR CapCut VERSI PC SIMPEL (Playwright + Chrome asli).

Satu akun per jalan, varian Individual saja (Pro Rp14.500 — model Jaspay:
bikin akun, cek promo, ambil link payment, jual Rp25.000).

Bedanya dengan capcut_v14.py:
- Pakai Google Chrome yang SUDAH terinstall di PC (channel="chrome").
  TIDAK perlu `python -m playwright install chromium` (tidak download
  Chromium ~150MB).
- TANPA pilihan varian Team, TANPA jumlah akun (1 akun per jalan),
  TANPA CDP — sesedikit mungkin yang bisa salah.
- Proxy OPSIONAL lewat env CAPCUT_PROXY (mis. proxy HTTPS URnetwork
  gratis, IP residensial — lihat "Dengan proxy URnetwork" di bawah).
- Selector teks v14 tetap dipakai (chooser CapCut itu <SPAN>, bukan
  <button> — pelajaran dari v13).

PERBAIKAN CARA CEK PROMO (10 Des 2026 malam, dari riset diskon):
- Popup sambutan "Rp14.500" CUMA IKLAN — tombol "Learn more"-nya
  cuma buka dialog paket yang sama, tanpa bawa kode promo. Jadi
  promo TIDAK dihitung dari teks popup sambutan.
- Yang dihitung: harga DI DIALOG "Tingkatkan". Promo beneran HANYA
  kalau dialog itu sendiri nunjukin harga coret Rp144.000 +
  Rp14.500 bulan pertama + tulisan renewal. Kalau dialog cuma
  nunjukin Rp144.000, akun itu TIDAK kebagian promo — Beli dilewati.
- Dialog kadang gagal load ("Unable to load plans") — script buka
  ulang sekali sebelum menyerah.
- 1 akun per jalan (jangan batch): bikin banyak akun dari satu IP
  itu pola yang CapCut flag sebagai aktivitas nggak biasa.

Alur TERVERIFIKASI 9 Des 2026 (4 akun tes jadi):
  /id-id/signup -> chooser "Lanjutkan dengan alamat email"
  -> isi email -> isi kata sandi, "Daftar" -> tanggal lahir acak
  -> OTP 6 digit (otomatis dari emailqu, manual kalau tidak datang)
  -> "Buka CapCut" -> dashboard -> "Tingkatkan" -> cek promo 14.500
  -> kalau promo ada, klik Beli -> ambil URL checkout sebagai link_payment.
  TIDAK masukin data bayar, TIDAK menyelesaikan pembayaran.

Cara jalan di PC (Windows):
  1. Install Python dari python.org (centang "Add python to PATH"),
     pastikan Google Chrome sudah terinstall.
  2. pip install playwright requests
  3. python capcut_pc.py
  4. Ikuti yang ditanya: password (dipakai untuk akun tes ini).
  5. Hasil: hasil-akun.txt berisi email | link_payment | status.
     Password TIDAK ditulis ke file.

Dengan proxy URnetwork (GRATIS, IP residensial — 10 Des 2026 malam):
  1. Buka https://ur.io, login akun URnetwork (shepia155),
     menu Proxies -> buat 1 proxy HTTPS -> Copy URL.
     (Gratis: 30 GB/hari. SOCKS5/WireGuard itu Pro berbayar —
     tidak perlu, HTTPS saja cukup.)
  2. Di PC (cmd), sebelum jalanin script:
     set CAPCUT_PROXY=https://<token>.<host>:<port>
     python capcut_pc.py
  Script cuma meneruskan URL proxy itu ke Chrome; token proxy
  tidak ditulis ke file hasil. Catatan jujur: IP residensial
  mengurangi risiko ke-detek, tapi promo tetap tergantung akun
  kebagian atau tidak (dialog yang menentukan).
"""
import os
import re
import time
import random
import requests
from getpass import getpass
from playwright.sync_api import sync_playwright

BULAN_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

STEALTH_JS = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
Object.defineProperty(navigator, 'languages',
    {get: () => ['id-ID', 'id', 'en-US', 'en']});
window.chrome = { runtime: {} };
"""


def jeda(a=0.8, b=2.5):
    time.sleep(random.uniform(a, b))


def tanggal_lahir_tes():
    """Tanggal lahir TES acak (bukan data asli siapa pun)."""
    return {"tahun": str(random.randint(1995, 2000)),
            "bulan": random.choice(BULAN_ID),
            "hari": str(random.randint(1, 28))}


def ambil_email_emailqu():
    """Ambil alamat email baru dari emailqu.com (API publik, tanpa login)."""
    username = requests.get(
        "https://emailqu.com/api/random-username", timeout=10).json()["username"]
    domains = requests.get(
        "https://emailqu.com/api/domains/random", timeout=10).json()["domains"]
    return f"{username}@{random.choice(domains)['domain']}"


def ambil_otp_emailqu(email, tunggu_detik=120):
    """Poll inbox emailqu sampai email dari CapCut datang, ambil kode
    6 digit dari subjek/body. Return None kalau tidak datang."""
    for _ in range(tunggu_detik // 5):
        try:
            data = requests.get(
                f"https://emailqu.com/api/public/emails/{email}",
                timeout=10).json()
            for mail in data.get("emails", []):
                if "capcut.com" in (mail.get("from") or ""):
                    teks = (mail.get("subject") or "") + "\n" + \
                           (mail.get("body_text") or "")
                    ketemu = re.findall(r"\b(\d{6})\b", teks)
                    if ketemu:
                        return ketemu[0]
        except Exception:
            pass
        time.sleep(5)
    return None


def isi_combobox(page, label, nilai, index=None):
    """Isi combobox (Bulan/Hari): coba select_option dulu, kalau bukan
    <select> asli, klik lalu pilih option-nya. Fallback: combobox
    ke-index (Bulan=0, Hari=1) kalau label tidak ketemu."""
    combos = [lambda: page.get_by_label(label)]
    if index is not None:
        combos.append(lambda: page.get_by_role("combobox").nth(index))
    last_err = None
    for get in combos:
        try:
            combo = get()
            try:
                combo.select_option(label=nilai, timeout=5000)
            except Exception:
                combo.click(timeout=5000)
                page.get_by_role("option", name=nilai).first.click(
                    timeout=5000)
            print(f"[+] {label} diisi: {nilai}")
            return True
        except Exception as e:
            last_err = e
            continue
    print(f"[!] Combobox {label} gagal: {last_err}")
    return False


def isi_tahun(page, tahun):
    """Isi field Tahun dengan beberapa locator cadangan.

    Run 7-8: langkah tanggal lahir muncul (teks 'tanggal lahir'
    ada) tapi get_by_label('Tahun') timeout — label field-nya
    ternyata bukan 'Tahun' di DOM ini."""
    candidates = [
        ("label Tahun", lambda: page.get_by_label("Tahun")),
        ("label Year", lambda: page.get_by_label("Year")),
        ("placeholder Tahun", lambda: page.locator('input[placeholder*="Tahun" i]')),
        ("placeholder YYYY", lambda: page.locator('input[placeholder*="YYYY"]')),
        ("inputmode numeric", lambda: page.locator('input[inputmode="numeric"]')),
    ]
    for nama, get in candidates:
        try:
            f = get()
            f.first.wait_for(state="visible", timeout=5000)
            f.first.fill(tahun, timeout=10000)
            print(f"[+] Tahun diisi ({nama}): {tahun}")
            return True
        except Exception:
            continue
    try:
        f = page.locator('input[type="text"]:visible').first
        f.wait_for(state="visible", timeout=5000)
        f.fill(tahun, timeout=10000)
        print(f"[+] Tahun diisi (fallback textbox pertama): {tahun}")
        return True
    except Exception:
        return False


def dump_dob(page):
    """Dump input + tombol Lanjutkan di langkah tanggal lahir."""
    try:
        return page.evaluate("""() => {
            const inputs = [...document.querySelectorAll('input')]
                .map(e => ({type: e.type, ph: e.placeholder || '',
                    aria: e.getAttribute('aria-label') || '',
                    val: e.value || '', vis: e.offsetParent !== null}));
            const btns = [...document.querySelectorAll('button')]
                .filter(b => (b.textContent || '').trim() === 'Lanjutkan')
                .map(b => ({disabled: b.disabled,
                    vis: b.offsetParent !== null,
                    cls: (b.className || '').slice(0, 80)}));
            return {inputs, btns};
        }""")
    except Exception as e:
        return f"(dump gagal: {e})"


def dump_kontrol(page):
    """Dump semua kontrol form di halaman (untuk diagnostik)."""
    try:
        return page.evaluate("""() => {
            const els = [...document.querySelectorAll(
                'input, select, [role="combobox"]')];
            return els.map(e => ({
                tag: e.tagName, type: e.type || '',
                ph: e.placeholder || '',
                aria: e.getAttribute('aria-label') || '',
                id: e.id || '', name: e.name || '',
                vis: e.offsetParent !== null,
            }));
        }""")
    except Exception as e:
        return f"(dump gagal: {e})"


def klik(scope, selector, nama="tombol", timeout=10000):
    """Klik elemen pertama yang TERLIHAT dari selector.

    CapCut merender duplikat tersembunyi dari teks yang sama
    (chooser 'Lanjutkan dengan alamat email' ada di SPAN yang
    kelihatan, tapi .first nyangkut di salinan tersembunyi dan
    wait_for visible-nya timeout 30 dtk — gagal di Simular Box
    11 Des). Jadi: tunggu attached, lalu klik salinan pertama
    yang is_visible(). scope bisa page atau locator (mis. dialog)."""
    loc = scope.locator(selector)
    try:
        loc.first.wait_for(state="attached", timeout=timeout)
    except Exception:
        pass
    target = None
    try:
        for el in loc.all():
            try:
                if el.is_visible():
                    target = el
                    break
            except Exception:
                continue
    except Exception:
        pass
    if target is None:
        target = loc.first
    try:
        target.click(timeout=timeout)
    except Exception:
        print(f"[!] Klik {nama} gagal, coba lagi...")
        jeda()
        target.click(timeout=timeout)


def klik_js_teks(page, teks, timeout=90, dalam=None):
    """Klik elemen berisi teks persis, via JS (textContent scan).

    Selector text= Playwright gagal berulang di Simular Box (run 1-3
    chooser, run 6 tombol Lanjutkan): elemen kelihatan di diagnostik
    tapi wait_for text= tetap timeout — quirk text engine di halaman
    CapCut. JS scan tidak kena masalah itu: cari SEMUA elemen yang
    teksnya sama persis, klik yang pertama TERLIHAT (bukan yang
    pertama di DOM). `dalam` = selector CSS pembatas (mis. dialog).
    Return True kalau berhasil diklik."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        hasil = page.evaluate("""(args) => {
            const root = args.dalam
                ? document.querySelector(args.dalam) : document;
            if (!root) return 'not-found';
            const els = [...root.querySelectorAll('span, button, a')]
                .filter(e => (e.textContent || '').trim() === args.teks);
            const t = els.find(e => {
                const r = e.getBoundingClientRect();
                return r.width > 0 && r.height > 0
                    && getComputedStyle(e).visibility !== 'hidden';
            });
            if (!t) return els.length ? 'hidden' : 'not-found';
            const btn = t.closest('button, a, [role="button"]');
            (btn || t).click();
            return 'clicked';
        }""", {"teks": teks, "dalam": dalam})
        if hasil == 'clicked':
            print(f"[+] Klik JS: {teks!r}")
            return True
        page.wait_for_timeout(2000)
    print(f"[!] Klik JS gagal ({timeout} dtk): {teks!r}")
    return False


def klik_teks(page, teks, nama="tombol", timeout=60, dalam=None):
    """Klik tombol berteks persis: JS scan dulu, fallback selector
    text= Playwright kalau JS gagal."""
    if klik_js_teks(page, teks, timeout=timeout, dalam=dalam):
        return True
    print(f"[!] Klik JS {nama} gagal, coba selector text=...")
    klik(page, f"text={teks}", nama, timeout=10000)
    return True


def tunggu_input_email(page, timeout=20):
    """True kalau input email terlihat dalam timeout detik."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for sel in ('input[type="email"]',):
            try:
                page.locator(sel).first.wait_for(state="visible",
                                                 timeout=2000)
                return True
            except Exception:
                pass
        try:
            page.get_by_placeholder("email").first.wait_for(
                state="visible", timeout=2000)
            return True
        except Exception:
            pass
        page.wait_for_timeout(1000)
    return False


def baca_dialog(page, timeout=30):
    """Baca teks dialog Tingkatkan; tunggu sampai ADA dialog yang
    berisi harga (Rp...) atau pesan error. Dashboard punya beberapa
    dialog (panel 'Kabar terbaru' dll) — dialog pertama belum tentu
    dialog harga, jadi scan semuanya. Return teks dialog harga
    (atau teks dialog terakhir kalau tidak ada yang berisi harga)."""
    deadline = time.time() + timeout
    terakhir = ""
    while time.time() < deadline:
        try:
            dialogs = page.locator("[role=dialog]").all()
            for d in dialogs:
                try:
                    teks = d.inner_text(timeout=3000)
                except Exception:
                    continue
                terakhir = teks
                if re.search(r"Rp\s*[\d.,]+", teks) or \
                        "Unable to load plans" in teks:
                    return teks
        except Exception:
            pass
        page.wait_for_timeout(2000)
    return terakhir


def tunggu_teks(page, teks, timeout=60):
    """True kalau teks muncul (visible) dalam timeout detik."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            page.locator(f"text={teks}").first.wait_for(state="visible",
                                                        timeout=3000)
            return True
        except Exception:
            pass
        page.wait_for_timeout(2000)
    return False


def tunggu_dan_isi_email(page, email, timeout=60):
    """Tunggu input email muncul lalu isi (Playwright fill).

    Render langkah email di box bisa lambat — run 4 gagal di sini
    (fill timeout 15 dtk). Poll 60 dtk. Return True kalau terisi."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for sel in ('input[type="email"]',):
            try:
                field = page.locator(sel).first
                field.wait_for(state="visible", timeout=3000)
                field.fill(email, timeout=10000)
                print("[+] Email diisi.")
                return True
            except Exception:
                pass
        try:
            field = page.get_by_placeholder("email").first
            field.wait_for(state="visible", timeout=3000)
            field.fill(email, timeout=10000)
            print("[+] Email diisi.")
            return True
        except Exception:
            page.wait_for_timeout(2000)
    return False


def buat_akun(browser, password):
    """Buat 1 akun tes Individual. Return (email, promo, link, err)."""
    email = None
    context = None
    page = None
    try:
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            locale="id-ID", timezone_id="Asia/Jakarta")
        context.add_init_script(STEALTH_JS)
        page = context.new_page()

        # 1. Email dari emailqu
        email = ambil_email_emailqu()
        print(f"[+] Email dari emailqu: {email}")
        jeda()

        # 2. Buka signup + chooser "Lanjutkan dengan alamat email".
        page.goto("https://www.capcut.com/id-id/signup",
                  wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)  # beri React waktu hydrate
        chooser_sel = ("text=Lanjutkan dengan alamat email, "
                       "text=Continue with email")
        # Klik chooser, lalu VERIFIKASI langkah email muncul. Klik JS
        # kadang hilang (diklik sebelum handler React nempel / elemen
        # ke-render ulang) — kalau 20 dtk tidak ada input, klik ulang
        # (maks 3x). Diagnostik 11 Des: klik JS yang mendarat
        # memajukan halaman dalam ~5 dtk (input type=email muncul).
        chooser_ok = False
        try:
            for _ in range(3):
                try:
                    if not klik_js_teks(page, "Lanjutkan dengan alamat email",
                                        timeout=60):
                        klik(page, chooser_sel, "chooser email",
                             timeout=30000)
                except Exception:
                    pass
                if tunggu_input_email(page, timeout=20):
                    chooser_ok = True
                    break
                print("[!] Klik chooser belum memajukan halaman, "
                      "coba lagi...")
            if not chooser_ok:
                raise RuntimeError("chooser tidak memajukan halaman")
        except Exception:
            print(f"[!] Judul halaman: {page.title()!r}")
            print(f"[!] URL halaman: {page.url}")
            try:
                tombol = page.locator("button").all_inner_texts()
                print(f"[!] Tombol yang kelihatan: {tombol[:10]}")
            except Exception:
                pass
            try:
                els = page.locator("text=Lanjutkan").all()
                print(f"[!] Elemen 'Lanjutkan' ({len(els)}):")
                for el in els[:5]:
                    try:
                        print(f"    <{el.evaluate('e => e.tagName')}> "
                              f"visible={el.is_visible()} "
                              f"teks={(el.inner_text() or '')[:60]!r}")
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                print(f"[!] iframe: {page.locator('iframe').count()}")
            except Exception:
                pass
            try:
                page.screenshot(path="error-chooser.png")
                print("[!] Screenshot disimpan: error-chooser.png")
            except Exception:
                pass
            raise
        jeda()

        # 3. Langkah email: cuma 1 kolom, isi email saja.
        # (Poll 60 dtk — render di box bisa lambat. Kalau klik
        # chooser ternyata tidak memajukan halaman, diagnostik
        # di bawah akan kelihatan di log.)
        if not tunggu_dan_isi_email(page, email, timeout=60):
            print(f"[!] Judul halaman: {page.title()!r}")
            print(f"[!] URL halaman: {page.url}")
            try:
                inputs = page.locator("input").all()
                print(f"[!] Input di halaman ({len(inputs)}):")
                for inp in inputs[:8]:
                    try:
                        print(f"    type={inp.get_attribute('type')!r} "
                              f"placeholder={inp.get_attribute('placeholder')!r} "
                              f"visible={inp.is_visible()}")
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                print(f"[!] Teks halaman (500): "
                      f"{(page.locator('body').inner_text() or '')[:500]!r}")
            except Exception:
                pass
            raise RuntimeError("field email tidak muncul 60 dtk")
        klik_teks(page, "Lanjutkan", "Lanjutkan (email)")
        print("[+] Email dikirim, menunggu langkah 'Buat akun'...")
        # Klik JS kadang hilang (seperti chooser/Daftar): kalau 20 dtk
        # tidak ada input password, klik 'Lanjutkan' ulang (maks 3x).
        # Lewat proxy + HP render bisa lambat, jadi tunggu lebih lama.
        pw_ok = False
        for _ in range(3):
            try:
                page.locator("input[type=password]").first.wait_for(
                    timeout=20000)
                pw_ok = True
                break
            except Exception:
                print("[!] Input password belum muncul, klik 'Lanjutkan' "
                      "lagi...")
                try:
                    klik_teks(page, "Lanjutkan", "Lanjutkan (email)",
                              timeout=30)
                except Exception:
                    pass
        if not pw_ok:
            try:
                print(f"[!] Teks halaman (300): "
                      f"{(page.locator('body').inner_text() or '')[:300]!r}")
            except Exception:
                pass
            raise RuntimeError("langkah 'Buat akun' tidak muncul")

        # 4. Langkah "Buat akun": isi kata sandi, klik "Daftar".
        page.locator("input[type=password]").first.fill(password, timeout=15000)
        klik_teks(page, "Daftar", "Daftar")
        print("[+] Pendaftaran dikirim, menunggu langkah tanggal lahir...")
        # Verifikasi: langkah tanggal lahir muncul? Kalau klik Daftar
        # hilang (seperti chooser run 5), klik ulang sekali.
        if not tunggu_teks(page, "tanggal lahir", timeout=30):
            print("[!] Langkah tanggal lahir tidak muncul, "
                  "klik Daftar ulang...")
            klik_teks(page, "Daftar", "Daftar", timeout=30)
            if not tunggu_teks(page, "tanggal lahir", timeout=60):
                raise RuntimeError("langkah tanggal lahir tidak muncul")

        # 5. Langkah tanggal lahir: isi Tahun/Bulan/Hari acak.
        dob = tanggal_lahir_tes()
        print(f"[+] Tanggal lahir tes: {dob['hari']} {dob['bulan']} {dob['tahun']}")
        if not isi_tahun(page, dob["tahun"]):
            print("[!] Field Tahun tidak ketemu, dump kontrol langkah ini:")
            print(dump_kontrol(page))
            raise RuntimeError("field Tahun tidak ditemukan")
        if not isi_combobox(page, "Bulan", dob["bulan"], index=0):
            print("[!] Combobox Bulan tidak ketemu, dump kontrol:")
            print(dump_kontrol(page))
            raise RuntimeError("combobox Bulan tidak ditemukan")
        if not isi_combobox(page, "Hari", dob["hari"], index=1):
            print("[!] Combobox Hari tidak ketemu, dump kontrol:")
            print(dump_kontrol(page))
            raise RuntimeError("combobox Hari tidak ditemukan")
        klik_teks(page, "Lanjutkan", "Lanjutkan (tanggal lahir)")
        print("[+] Tanggal lahir dikirim, menunggu kode OTP...")
        # Verifikasi langkah OTP muncul. Klik JS kadang tidak
        # memajukan (tombol disabled karena field belum valid, atau
        # klik hilang) — coba klik mouse beneran sekali.
        if not tunggu_teks(page, "Konfirmasi", timeout=20):
            print("[!] Langkah OTP tidak muncul, dump DOB + coba klik mouse:")
            print(dump_dob(page))
            try:
                box = page.evaluate("""() => {
                    const b = [...document.querySelectorAll('button')]
                        .find(x => (x.textContent || '').trim() === 'Lanjutkan'
                            && x.offsetParent !== null);
                    if (!b) return null;
                    const r = b.getBoundingClientRect();
                    return {x: r.x + r.width / 2, y: r.y + r.height / 2};
                }""")
                if box:
                    page.mouse.click(box['x'], box['y'])
                    print("[+] Klik mouse di tombol Lanjutkan.")
            except Exception as e:
                print(f"[!] Klik mouse gagal: {e}")
            if not tunggu_teks(page, "Konfirmasi", timeout=30):
                print("[!] Langkah OTP tetap tidak muncul, dump halaman:")
                try:
                    print(f"[!] URL: {page.url}")
                    print(f"[!] Teks halaman (800): "
                          f"{(page.locator('body').inner_text() or '')[:800]!r}")
                except Exception:
                    pass
                raise RuntimeError("langkah OTP tidak muncul setelah tanggal lahir")
        page.wait_for_timeout(3000)

        # 6. Langkah OTP: baca kode OTOMATIS dari API emailqu.
        otp = ambil_otp_emailqu(email, tunggu_detik=180)
        if not otp:
            print("[!] Kode tidak datang setelah 180 detik.")
            try:
                otp = input("Kode OTP dari EmailQu (ketik manual): ").strip()
            except EOFError:
                otp = ""
            if not otp:
                raise RuntimeError("kode OTP tidak didapat")

        print("[+] Kode OTP didapat, mengisi...")
        otp_field = page.locator(
            "input[autocomplete=one-time-code], input[name=otp], input[name=code]"
        )
        if otp_field.count() == 0:
            otp_field = page.locator("input:visible")
        otp_field.first.wait_for(timeout=15000)
        otp_field.first.fill(otp)
        print("[+] Kode diisi — terkirim otomatis, menunggu langkah 3/3...")
        # Langkah 3/3 ("Mulailah dengan ruang") kadang lambat di box —
        # tunggu 60 dtk, dump kalau tidak muncul (bisa jadi kode salah).
        if not tunggu_teks(page, "Buka CapCut", timeout=60):
            print("[!] Langkah 3/3 tidak muncul, dump halaman:")
            try:
                print(f"[!] URL: {page.url}")
                print(f"[!] Teks halaman (800): "
                      f"{(page.locator('body').inner_text() or '')[:800]!r}")
            except Exception:
                pass
            raise RuntimeError("langkah 3/3 (Buka CapCut) tidak muncul")

        # 7. Langkah "Mulailah dengan ruang": klik "Buka CapCut".
        klik_teks(page, "Buka CapCut", "Buka CapCut")
        print("[+] Akun jadi, masuk dashboard...")
        page.wait_for_timeout(5000)
        try:
            klik_teks(page, "Skip", "Skip", timeout=5)
        except Exception:
            pass
        jeda()

        # 8. Cek harga DI DIALOG "Tingkatkan" — dialog inilah sumber
        # kebenaran promo (riset diskon 10 Des malam). Popup sambutan
        # ditutup dulu supaya tidak menutupi tombol Tingkatkan.
        try:
            page.keyboard.press("Escape")
        except Exception:
            pass
        # Tutup semua panel/dialog yang menghalangi (mis. "Kabar
        # terbaru") — run 13 membaca panel berita, bukan dialog harga.
        try:
            for btn in page.locator(
                    "[role=dialog] button[aria-label='Close'], "
                    "[role=dialog] button[aria-label='Tutup']").all():
                try:
                    btn.click(timeout=2000)
                except Exception:
                    pass
        except Exception:
            pass
        jeda()
        klik_teks(page, "Tingkatkan", "Tingkatkan")
        teks_popup = baca_dialog(page, timeout=30)
        # Dialog kadang gagal load ("Unable to load plans") — tutup dan
        # buka ulang sekali sebelum menyerah.
        if "Unable to load plans" in teks_popup:
            print("[!] Dialog gagal load, buka ulang sekali...")
            try:
                page.keyboard.press("Escape")
            except Exception:
                pass
            jeda()
            klik_teks(page, "Tingkatkan", "Tingkatkan")
            teks_popup = baca_dialog(page, timeout=30)

        harga = re.findall(r"Rp([\d.,]+)", teks_popup)
        print(f"[+] Harga di dialog: {harga}")
        if not harga:
            print(f"[!] Isi dialog (800): {teks_popup[:800]!r}")
        # Promo dihitung HANYA kalau Rp14.500 muncul DI DIALOG ini
        # (harga coret Rp144.000 + Rp14.500 + renewal). Teks Rp14.500
        # di popup sambutan TIDAK dihitung — itu cuma iklan.
        promo = "14.500" in teks_popup
        print(f"[+] Promo Individual muncul: {promo}")
        page.screenshot(path="hasil.png")

        # 9. Link payment: cuma kalau promo muncul. Klik Beli pertama,
        # ambil URL checkout. TIDAK masukin data bayar.
        link_payment = None
        if promo:
            print("[+] Promo ada — klik Beli untuk ambil link payment...")
            url_awal = page.url
            try:
                klik_teks(page, "Beli", "Beli", dalam='[role="dialog"]')
            except Exception as e:
                print(f"[!] Klik Beli gagal: {e}")
                return email, True, None, "klik Beli gagal"
            page.wait_for_timeout(5000)
            for p in context.pages:
                try:
                    u = p.url
                except Exception:
                    continue
                if u != url_awal and ("checkout" in u or "pay" in u
                                      or "billing" in u or "order" in u):
                    link_payment = u
                    break
            if link_payment is None and page.url != url_awal:
                link_payment = page.url
            if link_payment:
                print(f"[+] LINK PAYMENT: {link_payment}")
                try:
                    teks_checkout = page.locator("body").inner_text(timeout=5000)
                except Exception:
                    teks_checkout = ""
                if "14.500" not in teks_checkout:
                    print("[!] Total 14.500 tidak ketemu di checkout — "
                          "cek manual sebelum bayar.")
                try:
                    page.screenshot(path="checkout.png")
                except Exception:
                    pass
            else:
                try:
                    body = page.locator("body").inner_text(timeout=5000)
                except Exception:
                    body = ""
                if ("tidak dapat melanjutkan" in body
                        or "aktivitas yang tidak biasa" in body):
                    print("[!] DIBLOKIR CapCut.")
                    return email, True, None, "DIBLOKIR CapCut"
                print("[!] Checkout tidak terbuka.")
                return email, True, None, "checkout tidak terbuka"
        else:
            print("[+] Tanpa promo — Beli dilewati.")

        return email, promo, link_payment, None

    except Exception as e:
        print(f"[!] GAGAL: {e}")
        if page is not None:
            try:
                page.screenshot(path="error.png")
            except Exception:
                pass
        return email, False, None, str(e)

    finally:
        if context is not None:
            try:
                context.close()
            except Exception:
                pass


def main():
    print("=== Generator CapCut PC — Individual, 1 akun ===")
    password = os.getenv("CAPCUT_PASSWORD") or getpass(
        "Password (untuk akun tes ini): ")
    proxy_url = os.environ.get("CAPCUT_PROXY", "").strip()
    if proxy_url:
        # Sembunyikan token proxy (label pertama host) dari log.
        host = proxy_url.split("://", 1)[-1]
        host_tampil = host.split(".", 1)[-1] if "." in host else host
        print(f"[+] Proxy aktif: {host_tampil}")

    with sync_playwright() as p:
        # Pakai Chrome yang sudah terinstall di PC — tanpa download Chromium.
        launch_kwargs = dict(headless=False, channel="chrome")
        if proxy_url:
            launch_kwargs["proxy"] = {"server": proxy_url}
        try:
            browser = p.chromium.launch(**launch_kwargs)
        except Exception:
            # Proot Ubuntu / Linux tanpa Chrome terinstall: pakai
            # Chromium bawaan Playwright (python3 -m playwright install chromium).
            print("[!] Chrome tidak ketemu, pakai Chromium bawaan Playwright...")
            launch_kwargs.pop("channel", None)
            try:
                browser = p.chromium.launch(**launch_kwargs)
            except Exception:
                # Tanpa layar (Xvfb tidak jalan): pakai headless.
                print("[!] Tanpa layar, pakai headless...")
                launch_kwargs["headless"] = True
                browser = p.chromium.launch(**launch_kwargs)
        email, promo, link, err = buat_akun(browser, password)
        browser.close()

    print("\n===== HASIL =====")
    if err:
        status = f"GAGAL: {err}"
    elif promo and link:
        status = "PROMO + LINK OK"
    elif promo:
        status = "PROMO, LINK GAGAL"
    else:
        status = "TIDAK ADA PROMO"
    print(f"{email} — {status}")
    if link:
        print(f"LINK: {link}")
    with open("hasil-akun.txt", "w") as f:
        f.write(f"Individual | {email} | {link or '-'} | {status}\n")
    print("[+] Hasil ditulis ke hasil-akun.txt")
    try:
        input("Enter untuk menutup...")
    except EOFError:
        pass


if __name__ == "__main__":
    main()
