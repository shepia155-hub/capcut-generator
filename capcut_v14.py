"""capcut_v14.py — GENERATOR TES CapCut, 1-10 akun per jalan (Playwright).

v14 = v13 + PERBAIKAN SELECTOR (10 Des 2026, dari hasil jalan v13):
- Bukti dari diagnostik v13: chooser ADA dan TERLIHAT, tapi teksnya
  dibungkus <SPAN> (bukan <button>). Selector `button:has-text(...)`
  tidak pernah bisa ketemu — itu penyebab timeout dari v9 sampai v13.
- Perbaikan: SEMUA klik tombol di alur signup diganti ke selector
  teks tanpa tag (`text='...'`) — chooser, Lanjutkan, Daftar,
  Buka CapCut, Skip, Tingkatkan, Beli. Selector lama `button:has-text`
  dihapus dari alur.
- Stealth v13 tetap dipakai (tanpa spoof UA + init script webdriver).

v13 = v12 + STEALTH (percobaan atasi deteksi otomasi, 10 Des 2026):
- Temuan dari jalan v12: UA palsu script (Chrome 131 Windows) tidak
  konsisten dengan client hints browser asli (Chromium 159) — ketahuan.
- Perbaikan: HAPUS spoof UA (pakai UA asli Chromium), tambah init
  script yang menyembunyikan navigator.webdriver + plugin palsu +
  window.chrome, supaya terlihat seperti browser biasa.
- Kalau chooser tetap gagal, diagnostik ikut mencetak nilai
  navigator.webdriver, elemen berisi 'Lanjutkan' (tag + terlihat?),
  dan daftar iframe — jadi ketahuan apakah form memang tidak
  di-render atau cuma salah selector.

v12 = v11 + perbaikan AUDIT 10 Des 2026 (tes manual browser HP):
- PENYEBAB chooser tidak ketemu di Termux: CapCut me-redirect /signup
  ke /id-id/signup (lokalisasi Indonesia). Browser HP biasa ke-redirect
  dan chooser "Lanjutkan dengan alamat email" MUNCUL normal. Playwright
  tanpa locale Indonesia TIDAK ke-redirect — halaman tetap /signup
  berbahasa Inggris (judul 'Sign up - CapCut', menu Video Studio dll.)
  dan chooser tidak ditemukan. BUKAN blokir CapCut, BUKAN jaringan,
  BUKAN soal timeout.
- Perbaikan: context pakai locale="id-ID" + timezone Asia/Jakarta,
  buka langsung https://www.capcut.com/id-id/signup, tunggu URL
  jadi /id-id/signup sebelum cari chooser.
- Diagnostik baru saat gagal: screenshot, console log, pageerror,
  request gagal + response status >= 400, URL/judul akhir, daftar
  tombol + heading. Timeout chooser TETAP 30 detik (tidak diperpanjang).

v11 = v10 + dukungan PROXY residensial via env CAPCUT_PROXY
(format: http://user:pass@host:port atau http://host:port).
Dipakai buat niru Jaspay: VPS jalan di IP datacenter, tapi traffic
browser lewat proxy residensial supaya CapCut tidak flag Beli.
Tanpa CAPCUT_PROXY, jalan langsung seperti v10.

v10 = v9 + perbaikan langkah chooser buat koneksi lambat / Termux:
- goto pakai wait_until="domcontentloaded" (timeout 60 dtk)
- chooser ditunggu sampai 30 dtk (sebelumnya klik langsung, timeout 10 dtk)
- kalau chooser tetap gagal, print judul + URL halaman + daftar tombol
  yang kelihatan, supaya ketahuan apakah halaman belum ke-load, tampil
  beda, atau ke-block.

v9 = v8 + pilihan VARIAN (sesuai promo Jaspay, 3 pilihan):
  1. Individual      — Pro Rp14.500
  2. Team Head 2 Seat — Rp17.000/seat (Jaspay), total ±Rp34.500
  3. Team Head 5 Seat — Rp17.000/seat (Jaspay), total ±Rp86.000

Catatan harga Tim: di popup akun tes kami harganya Rp17.250/seat,
bukan Rp17.000 — tapi totalnya cocok (17.250 x 2 = 34.500,
17.250 x 5 = 86.250 ≈ 86.000). Script menerima 17.250 ATAU 17.000
sebagai tanda promo Tim.

Perilaku per varian:
- Cek promo: Individual cari "14.500" di popup; Team Head cari
  "17.250" atau "17.000".
- Klik Beli: Individual = tombol Beli pertama di popup; Team Head =
  tombol Beli kedua (kartu Team). Setelah checkout terbuka, script
  mengecek apakah total di halaman checkout cocok dengan varian
  (14.500 / 34.500 / 86.000) — kalau tidak cocok, link tetap dicatat
  tapi diberi tanda "TOTAL TIDAK COCOK, cek manual".
- CATATAN: pemilihan jumlah seat (2 vs 5) di halaman checkout BELUM
  terverifikasi langsung — script mengambil link checkout Team apa
  adanya; kalau totalnya tidak cocok, atur jumlah seat manual di
  halaman checkout sebelum bayar.
- Kalau promo TIDAK ada, Beli dilewati. Kalau CapCut memblokir Beli
  ("aktivitas yang tidak biasa / tidak dapat melanjutkan" — pernah
  terjadi di akun tes #1), link dicatat DIBLOKIR dan lanjut ke akun
  berikutnya.
- Link payment kemungkinan cepat kedaluwarsa — Jaspay garansinya cuma
  30 menit dan hanya untuk link error. Link harus langsung dipakai/
  bayar begitu didapat.
- Hasil ditulis ke hasil-akun.txt: varian | email | link_payment |
  status. Password TIDAK ditulis ke file.
- MAKS 10 per jalan, tes kecil-kecilan. TIDAK masukin data bayar,
  TIDAK menyelesaikan pembayaran, TIDAK klaim kredit.

Alur TERVERIFIKASI PENUH 9 Des 2026 (dicek langsung, 4 akun tes jadi):
  /signup -> chooser ("Lanjutkan dengan alamat email")
  -> langkah email: SATU kolom email, tombol "Lanjutkan" (type=button),
     TANPA password, TANPA CAPTCHA.
  -> langkah "Buat akun": email terisi + kolom kata sandi, tombol "Daftar",
     checkbox promo dibiarkan kosong, TANPA CAPTCHA.
  -> langkah "Kapan tanggal lahir Anda?": textbox "Tahun", combobox
     "Bulan", combobox "Hari", tombol "Lanjutkan" (disabled sampai terisi),
     TANPA CAPTCHA. TIDAK ADA langkah gender.
  -> langkah "Konfirmasi Alamat Email Anda" (2/3): kode OTP 6 digit —
     SATU textbox di balik 6 kotak, kode TERKIRIM OTOMATIS setelah
     6 digit terisi (TIDAK ADA tombol verifikasi), kirim ulang setelah
     hitung mundur ~60 detik, TANPA CAPTCHA. Kode dari
     admin@mail.capcut.com, berlaku 48 jam, ada di subjek email.
  -> langkah 3/3 "Mulailah dengan ruang": nama ruang terisi otomatis,
     undang anggota opsional, tombol "Buka CapCut" — akun SUDAH jadi.
  -> dashboard "Proyek saya": cek harga di popup "Tingkatkan" — promo
     bulan pertama Pro Rp14.500 / Tim Rp17.250 TIDAK dijamin tiap akun
     (tes 4 akun: 3 dapat promo, 1 cuma harga normal Rp144.000/Rp86.500).
  -> klik "Beli" di popup: BELUM terverifikasi mulus — akun tes #1
     DIBLOKIR CapCut di langkah ini (4x percobaan gagal). v8/v9 menguji
     langkah ini per akun dan mencatat hasilnya.

Jalankan di PC:  pip install -r requirements.txt
                 python -m playwright install chromium
                 python capcut_v14.py

Di Termux: pakai proot-distro Ubuntu, lalu di dalam Ubuntu:
  apt update && apt install -y python3 python3-pip git xvfb libatomic1
  pip install -r requirements.txt --break-system-packages
  python3 -m playwright install chromium
  python3 -m playwright install-deps chromium
  xvfb-run -a python3 capcut_v14.py
JANGAN install chromium-browser (stub snap Ubuntu 24.04, bikin script
salah deteksi browser). Pakai Chromium bawaan Playwright.
(atau set CDP_URL kalau Chrome jalan di tempat lain.)
"""
import os
import re
import shutil
import time
import random
import requests
from getpass import getpass
from playwright.sync_api import sync_playwright

BULAN_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

VIEWPORTS = [(1366, 768), (1920, 1080), (1536, 864)]
# v13: JANGAN spoof User-Agent — UA palsu (Chrome 131 Windows) tidak
# konsisten dengan client hints browser asli (Chromium 159) dan malah
# jadi penanda otomasi. Pakai UA asli Chromium bawaan Playwright.
STEALTH_JS = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
Object.defineProperty(navigator, 'languages',
    {get: () => ['id-ID', 'id', 'en-US', 'en']});
window.chrome = { runtime: {} };
"""

# 3 varian sesuai promo Jaspay.
# beli_index: urutan tombol Beli di popup (0 = Individual, 1 = Team).
VARIAN = {
    "1": {"nama": "Individual", "promo": ["14.500"],
          "total": "14.500", "beli_index": 0},
    "2": {"nama": "Team Head 2 Seat", "promo": ["17.250", "17.000"],
          "total": "34.500", "beli_index": 1},
    "3": {"nama": "Team Head 5 Seat", "promo": ["17.250", "17.000"],
          "total": "86.000", "beli_index": 1},
}


def jeda(a=0.8, b=2.5):
    """Jeda acak antar langkah, biar tidak seperti robot."""
    time.sleep(random.uniform(a, b))


def tanggal_lahir_tes():
    """Tanggal lahir TES acak (bukan data asli siapa pun).
    Tahun 1995-2000, bulan dan hari acak (hari 1-28 biar aman semua bulan)."""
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


def isi_combobox(page, label, nilai):
    """Isi combobox (Bulan/Hari): coba select_option dulu, kalau bukan
    <select> asli, klik lalu pilih option-nya."""
    combo = page.get_by_label(label)
    try:
        combo.select_option(label=nilai, timeout=5000)
    except Exception:
        combo.click()
        page.get_by_role("option", name=nilai).first.click()


def klik(page, selector, nama="tombol", timeout=10000):
    """Klik dengan 1x coba ulang kalau gagal."""
    loc = page.locator(selector).first
    try:
        loc.click(timeout=timeout)
    except Exception:
        print(f"[!] Klik {nama} gagal, coba lagi...")
        jeda()
        loc.click(timeout=timeout)


def cari_chromium():
    """Cari Chromium terpasang: env dulu, lalu PATH, lalu None
    (pakai Chromium bawaan Playwright)."""
    env = os.getenv("CHROMIUM_PATH")
    if env and os.path.exists(env):
        return env
    for nama in ("chromium", "chromium-browser", "google-chrome",
                 "google-chrome-stable"):
        path = shutil.which(nama)
        if path:
            return path
    return None


def ambil_link_payment(page, context, varian):
    """Klik Beli sesuai varian lalu ambil URL checkout sebagai link_payment.
    Return (link_atau_None, status). Tidak memasukkan data bayar."""
    url_awal = page.url
    try:
        dialog = page.locator("[role=dialog]").first
        dialog.locator("text='Beli'").nth(
            varian["beli_index"]).click(timeout=10000)
    except Exception as e:
        return None, f"klik Beli gagal: {e}"
    page.wait_for_timeout(5000)

    # Checkout bisa terbuka di tab baru atau tab yang sama.
    halaman_checkout = None
    link = None
    for p in context.pages:
        try:
            u = p.url
        except Exception:
            continue
        if u != url_awal and ("checkout" in u or "pay" in u
                              or "billing" in u or "order" in u):
            halaman_checkout = p
            link = u
            break
    if link is None and page.url != url_awal:
        halaman_checkout = page
        link = page.url

    if link is None:
        # Checkout tidak terbuka — cek apakah CapCut memblokir.
        try:
            body = page.locator("body").inner_text(timeout=5000)
        except Exception:
            body = ""
        if ("tidak dapat melanjutkan" in body
                or "aktivitas yang tidak biasa" in body):
            return None, "DIBLOKIR CapCut"
        return None, "checkout tidak terbuka"

    # Verifikasi total di halaman checkout cocok dengan varian.
    try:
        teks_checkout = halaman_checkout.locator("body").inner_text(timeout=5000)
    except Exception:
        teks_checkout = ""
    if varian["total"] in teks_checkout:
        return link, "ok"
    return link, (f"ok, TAPI total {varian['total']} tidak ketemu di "
                  "checkout — cek manual jumlah seat sebelum bayar")


def buat_akun(browser, nomor, password, varian):
    """Buat 1 akun tes. Return (email, promo_bool, link_payment, err)."""
    email = None
    context = None
    page = None
    try:
        lebar, tinggi = random.choice(VIEWPORTS)
        context = browser.new_context(
            viewport={"width": lebar, "height": tinggi},
            locale="id-ID", timezone_id="Asia/Jakarta")
        # v13: patch anti-deteksi — jalan di semua halaman context ini.
        context.add_init_script(STEALTH_JS)
        page = context.new_page()
        # Diagnostik v12: kumpulkan console log, pageerror, request
        # gagal, dan response error — dicetak kalau chooser gagal.
        konsol = []
        galat_halaman = []
        req_gagal = []
        resp_gagal = []
        page.on("console", lambda m: konsol.append(
            f"{m.type}: {m.text}"))
        page.on("pageerror", lambda e: galat_halaman.append(str(e)))
        page.on("requestfailed", lambda r: req_gagal.append(
            f"{r.url} :: {r.failure}"))
        def _cek_respons(resp):
            if resp.status >= 400:
                resp_gagal.append(f"{resp.status} {resp.url}")
        page.on("response", _cek_respons)

        # 1. Email dari emailqu
        email = ambil_email_emailqu()
        print(f"[+] Email dari emailqu: {email}")
        jeda()

        # v12: buka langsung URL lokal yang terverifikasi manual
        # (browser HP biasa ke-redirect ke sini dan chooser muncul).
        page.goto("https://www.capcut.com/id-id/signup",
                  wait_until="domcontentloaded", timeout=60000)
        try:
            page.wait_for_url("**/id-id/signup**", timeout=30000)
        except Exception:
            print(f"[!] URL tidak jadi /id-id/signup — URL saat ini: "
                  f"{page.url}")

        # 2. Chooser — klik "Lanjutkan dengan alamat email".
        # Di koneksi lambat halaman butuh waktu render; tunggu tombolnya
        # sampai 30 dtk. Kalau tetap gagal, print diagnosa supaya ketahuan
        # apakah halaman belum ke-load, tampil beda, atau ke-block.
        # v14: teks chooser dibungkus <SPAN>, bukan <button> — pakai
        # selector teks tanpa tag (hasil diagnostik v13).
        chooser_sel = ("text='Lanjutkan dengan alamat email', "
                       "text='Continue with email'")
        try:
            page.locator(chooser_sel).first.wait_for(timeout=30000)
            klik(page, chooser_sel, "chooser email", timeout=30000)
        except Exception:
            print(f"[!] Judul halaman: {page.title()!r}")
            print(f"[!] URL halaman: {page.url}")
            try:
                tombol = page.locator("button").all_inner_texts()
                print(f"[!] Tombol yang kelihatan ({len(tombol)}): "
                      f"{tombol[:10]}")
            except Exception:
                print("[!] Tidak bisa baca daftar tombol.")
            try:
                judul2 = page.locator("h1, h2").all_inner_texts()
                print(f"[!] Heading: {judul2[:5]}")
            except Exception:
                pass
            print(f"[!] Console ({len(konsol)}): {konsol[-10:]}")
            print(f"[!] Pageerror ({len(galat_halaman)}): "
                  f"{galat_halaman[-5:]}")
            print(f"[!] Request gagal ({len(req_gagal)}): "
                  f"{req_gagal[-10:]}")
            print(f"[!] Response >=400 ({len(resp_gagal)}): "
                  f"{resp_gagal[-10:]}")
            try:
                page.screenshot(path=f"error-chooser-{nomor}.png")
                print(f"[!] Screenshot disimpan: error-chooser-{nomor}.png")
            except Exception:
                pass
            # v13: fakta DOM — apakah form memang tidak di-render,
            # atau cuma salah selector.
            try:
                print(f"[!] navigator.webdriver: "
                      f"{page.evaluate('navigator.webdriver')}")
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
                fr = page.locator("iframe").all()
                print(f"[!] iframe ({len(fr)}): "
                      f"{[(f.get_attribute('src') or '')[:80] for f in fr[:5]]}")
            except Exception:
                pass
            raise
        jeda()

        # 3. Langkah email: cuma 1 kolom, isi email saja.
        page.get_by_placeholder("email").first.fill(email, timeout=15000)
        klik(page,
             "text='Lanjutkan', text='Continue'",
             "Lanjutkan (email)")
        print("[+] Email dikirim, menunggu langkah 'Buat akun'...")
        page.locator("input[type=password]").first.wait_for(timeout=15000)

        # 4. Langkah "Buat akun": isi kata sandi, klik "Daftar".
        page.locator("input[type=password]").first.fill(password, timeout=15000)
        klik(page,
             "text='Daftar', text='Sign up'",
             "Daftar")
        print("[+] Pendaftaran dikirim, menunggu langkah tanggal lahir...")
        page.get_by_label("Tahun").wait_for(timeout=15000)

        # 5. Langkah tanggal lahir: isi Tahun/Bulan/Hari acak.
        dob = tanggal_lahir_tes()
        print(f"[+] Tanggal lahir tes: {dob['hari']} {dob['bulan']} {dob['tahun']}")
        page.get_by_label("Tahun").fill(dob["tahun"], timeout=15000)
        isi_combobox(page, "Bulan", dob["bulan"])
        isi_combobox(page, "Hari", dob["hari"])
        klik(page,
             "text='Lanjutkan', text='Continue'",
             "Lanjutkan (tanggal lahir)")
        print("[+] Tanggal lahir dikirim, menunggu kode OTP...")
        page.wait_for_timeout(3000)

        # 6. Langkah OTP: baca kode OTOMATIS dari API emailqu.
        otp = ambil_otp_emailqu(email)
        if not otp:
            print("[!] Kode tidak datang setelah 120 detik.")
            otp = input("Kode OTP dari EmailQu (ketik manual): ").strip()

        print("[+] Kode OTP didapat, mengisi...")
        otp_field = page.locator(
            "input[autocomplete=one-time-code], input[name=otp], input[name=code]"
        )
        if otp_field.count() == 0:
            otp_field = page.locator("input:visible")
        otp_field.first.wait_for(timeout=15000)
        otp_field.first.fill(otp)
        print("[+] Kode diisi — terkirim otomatis, menunggu langkah 3/3...")
        page.locator(
            "text='Buka CapCut', text='Open CapCut'"
        ).first.wait_for(timeout=20000)

        # 7. Langkah "Mulailah dengan ruang": klik "Buka CapCut".
        klik(page,
             "text='Buka CapCut', text='Open CapCut'",
             "Buka CapCut")
        print("[+] Akun jadi, masuk dashboard...")
        page.wait_for_timeout(5000)

        # Survei onboarding kadang muncul — lewati saja kalau ada.
        try:
            page.locator("text='Skip'").first.click(timeout=3000)
        except Exception:
            pass
        jeda()

        # 8. Cek harga: buka popup "Tingkatkan", baca harga sesuai varian.
        klik(page, "text='Tingkatkan'", "Tingkatkan")
        page.wait_for_timeout(3000)
        try:
            teks_popup = page.locator("[role=dialog]").first.inner_text(timeout=5000)
        except Exception:
            teks_popup = page.locator("body").inner_text()

        harga = re.findall(r"Rp([\d.,]+)", teks_popup)
        print(f"[+] Harga di popup: {harga}")
        promo = any(m in teks_popup for m in varian["promo"])
        print(f"[+] Promo {varian['nama']} muncul: {promo}")
        if promo:
            print(f"=== AKUN {nomor}: promo {varian['nama']} MUNCUL ===")
        else:
            print(f"=== AKUN {nomor}: TIDAK ADA PROMO — cuma harga normal ===")

        page.screenshot(path=f"hasil-{nomor}.png")

        # 9. Link payment: cuma kalau promo muncul. Klik Beli sesuai
        # varian, ambil URL checkout. TIDAK masukin data bayar,
        # TIDAK menyelesaikan bayar.
        link_payment = None
        if promo:
            print(f"[+] Promo ada — klik Beli ({varian['nama']}) "
                  "untuk ambil link payment...")
            link_payment, status_link = ambil_link_payment(
                page, context, varian)
            if link_payment:
                print(f"[+] LINK PAYMENT: {link_payment}")
                print(f"[+] Status link: {status_link}")
                try:
                    page.screenshot(path=f"checkout-{nomor}.png")
                except Exception:
                    pass
            else:
                print(f"[!] Link payment gagal: {status_link}")
        else:
            print("[+] Tanpa promo — Beli dilewati.")
            status_link = "Beli dilewati (tanpa promo)"

        return email, promo, link_payment, None

    except Exception as e:
        print(f"[!] Akun {nomor} GAGAL: {e}")
        if page is not None:
            try:
                page.screenshot(path=f"error-{nomor}.png")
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
    # Pilihan varian: 3, sesuai promo Jaspay.
    print("Pilih varian (sesuai promo):")
    print("  1. Individual — Pro Rp14.500")
    print("  2. Team Head 2 Seat — Rp17.000/seat, total ±Rp34.500")
    print("  3. Team Head 5 Seat — Rp17.000/seat, total ±Rp86.000")
    pilihan = input("Varian (1/2/3): ").strip()
    varian = VARIAN.get(pilihan, VARIAN["1"])
    print(f"[+] Varian: {varian['nama']}")

    # Pilihan jumlah: 1-10, tes kecil-kecilan.
    try:
        jumlah = int(input("Mau berapa akun? (1-10): ").strip())
    except ValueError:
        jumlah = 1
    jumlah = max(1, min(10, jumlah))
    print(f"[+] Jalan {jumlah} akun {varian['nama']}, 1 per 1, "
          "password sama semua.")

    # Password ditanya 1x di awal, dipakai sama untuk semua akun tes.
    password = os.getenv("CAPCUT_PASSWORD") or getpass(
        "Password (dipakai sama untuk semua akun tes): ")

    with sync_playwright() as p:
        cdp = os.getenv("CDP_URL")
        chromium_path = cari_chromium()
        if chromium_path:
            print(f"[+] Chromium: {chromium_path}")
        proxy_url = os.getenv("CAPCUT_PROXY")
        proxy = {"server": proxy_url} if proxy_url else None
        if proxy:
            host = proxy_url.split("@")[-1]
            print(f"[+] Proxy: {host}")

        if cdp:
            browser = p.chromium.connect_over_cdp(cdp)
        elif chromium_path:
            browser = p.chromium.launch(headless=False,
                                        executable_path=chromium_path,
                                        proxy=proxy)
        else:
            browser = p.chromium.launch(headless=False, proxy=proxy)

        hasil = []
        for nomor in range(1, jumlah + 1):
            print(f"\n===== AKUN {nomor}/{jumlah} ({varian['nama']}) =====")
            email, promo, link, err = buat_akun(
                browser, nomor, password, varian)
            hasil.append((nomor, email, promo, link, err))
            if nomor < jumlah:
                jeda_antar = random.randint(30, 60)
                print(f"[+] Jeda {jeda_antar} detik sebelum akun berikutnya...")
                time.sleep(jeda_antar)

        if not cdp:
            browser.close()

    # Ringkasan akhir.
    print(f"\n===== RINGKASAN ({varian['nama']}) =====")
    baris = []
    for nomor, email, promo, link, err in hasil:
        if err:
            status = f"GAGAL: {err}"
        elif promo and link:
            status = "PROMO + LINK OK"
        elif promo:
            status = "PROMO, LINK GAGAL"
        else:
            status = "TIDAK ADA PROMO"
        print(f"{nomor}. {email} — {status}")
        if link:
            print(f"    LINK: {link}")
        baris.append(
            f"{nomor}. {varian['nama']} | {email} | {link or '-'} | {status}")
    kena_promo = sum(1 for _, _, promo, _, err in hasil if promo and not err)
    ada_link = sum(1 for _, _, _, link, _ in hasil if link)
    print(f"[+] {kena_promo}/{jumlah} akun dapat promo, {ada_link} dapat link payment.")
    with open("hasil-akun.txt", "w") as f:
        f.write("\n".join(baris) + "\n")
    print("[+] Hasil ditulis ke hasil-akun.txt")
    input("Enter untuk menutup...")


if __name__ == "__main__":
    main()
