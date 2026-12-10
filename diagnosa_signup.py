"""diagnosa_signup.py — DIAGNOSA ONLY (tidak daftar, tidak buat akun).

Memeriksa kenapa chooser signup CapCut tidak muncul di Playwright,
padahal di browser biasa muncul. Jalankan:
  xvfb-run -a python3 diagnosa_signup.py
Hasil: printout di terminal + diagnosa-signup.png + diagnosa-signup.html
(+ diagnosa-signup-masuk.png kalau tombol 'Masuk' berhasil diklik).
"""
import time
from playwright.sync_api import sync_playwright

URL = "https://www.capcut.com/id-id/signup"


def dump_buttons(page, label):
    print(f"\n--- {label} ---")
    try:
        btns = page.locator("button").all_inner_texts()
        print(f"Tombol <button> ({len(btns)}): {btns[:15]}")
    except Exception as e:
        print(f"Tombol gagal dibaca: {e}")
    try:
        roles = page.locator("[role=button]").all_inner_texts()
        print(f"[role=button] ({len(roles)}): {roles[:15]}")
    except Exception as e:
        print(f"role=button gagal dibaca: {e}")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/131.0.0.0 Safari/537.36"),
            locale="id-ID", timezone_id="Asia/Jakarta")
        page = context.new_page()
        konsol = []
        gagal = []

        def _on_console(m):
            if m.type == "error":
                konsol.append(m.text[:200])

        def _on_gagal(r):
            gagal.append(f"{r.url[:120]} :: {r.failure}")

        page.on("console", _on_console)
        page.on("pageerror", lambda e: konsol.append(f"pageerror: {e}"))
        page.on("requestfailed", _on_gagal)

        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(8000)
        print(f"Judul: {page.title()!r}")
        print(f"URL: {page.url}")
        print("webdriver:", page.evaluate("navigator.webdriver"))
        print("languages:", page.evaluate("navigator.languages"))
        print("userAgent:", page.evaluate("navigator.userAgent")[:100])
        dump_buttons(page, "Tombol saat halaman dimuat")

        # Elemen apa pun yang mengandung kata 'Lanjutkan' — jenis
        # elemennya (button? a? div?) yang menentukan selector benar.
        try:
            els = page.locator("text=Lanjutkan").all()
            print(f"\nElemen berisi 'Lanjutkan' ({len(els)}):")
            for el in els[:10]:
                try:
                    tag = el.evaluate("e => e.tagName")
                    role = el.get_attribute("role")
                    txt = (el.inner_text() or "")[:80].replace("\n", " ")
                    vis = el.is_visible()
                    print(f"  <{tag}> role={role} visible={vis} "
                          f"teks={txt!r}")
                except Exception as e:
                    print(f"  (gagal baca satu elemen: {e})")
        except Exception as e:
            print(f"Cari 'Lanjutkan' gagal: {e}")

        # iframe (tombol Google adalah iframe; form mungkin juga)
        try:
            frames = page.locator("iframe").all()
            print(f"\niframe ({len(frames)}):")
            for f in frames[:10]:
                print(f"  src={(f.get_attribute('src') or '')[:150]}")
        except Exception as e:
            print(f"iframe gagal dibaca: {e}")

        # Teks utama halaman
        try:
            main_txt = page.locator("main").first.inner_text(timeout=5000)
            print(f"\nTeks <main> (500 karakter pertama):\n{main_txt[:500]!r}")
        except Exception:
            try:
                body_txt = page.locator("body").inner_text(timeout=5000)
                print(f"\nTeks <body> (500 karakter pertama):"
                      f"\n{body_txt[:500]!r}")
            except Exception as e:
                print(f"Baca teks halaman gagal: {e}")

        # Penanda captcha / bot-check di HTML
        try:
            body_html = page.content()
            for kata in ("captcha", "robot", "challenge",
                         "tidak biasa", "unusual"):
                if kata.lower() in body_html.lower():
                    print(f"[!] Kata {kata!r} ADA di HTML halaman")
            print("[!] Cek kata captcha/robot selesai")
        except Exception as e:
            print(f"Cek kata gagal: {e}")

        page.screenshot(path="diagnosa-signup.png")
        with open("diagnosa-signup.html", "w") as f:
            f.write(page.content())
        print("[+] Screenshot: diagnosa-signup.png | "
              "HTML: diagnosa-signup.html")

        # Langkah 2: klik tombol 'Masuk' di header (hanya membuka dialog
        # login, tidak mengisi apa pun) lalu lihat apakah form muncul.
        try:
            masuk = page.locator("button:has-text('Masuk')").first
            masuk.click(timeout=5000)
            page.wait_for_timeout(3000)
            print("\n[+] Tombol 'Masuk' diklik — cek lagi:")
            dump_buttons(page, "Tombol setelah klik Masuk")
            page.screenshot(path="diagnosa-signup-masuk.png")
        except Exception as e:
            print(f"\n[!] Klik 'Masuk' gagal/dilewati: {e}")

        print(f"\nConsole error ({len(konsol)}): {konsol[:5]}")
        print(f"Request gagal ({len(gagal)}): {gagal[:5]}")
        browser.close()
    input("Enter untuk menutup...")


if __name__ == "__main__":
    main()
