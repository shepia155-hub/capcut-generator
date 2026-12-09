# Tutorial Termux — jalanin generator di HP

## 1. Install Termux

Download Termux dari **F-Droid** (f-droid.org), bukan Play Store —
versi Play Store sudah tidak diupdate. Buka Termux.

## 2. Update + install alat dasar

```bash
pkg update && pkg upgrade -y
pkg install -y proot-distro git
```

## 3. Install Ubuntu di dalam Termux

```bash
proot-distro install ubuntu
proot-distro login ubuntu
```

Download pertama sekitar 200-300 MB, tunggu sampai selesai. Setelah
ini prompt berubah — kamu sudah di dalam Ubuntu.

## 4. Di dalam Ubuntu — install kebutuhan

```bash
apt update && apt install -y python3 python3-pip chromium-browser git
```

## 5. Clone repo + install library Python

```bash
git clone https://github.com/shepya155-hub/capcut-generator.git
cd capcut-generator
pip install -r requirements.txt
```

## 6. Jalanin generator

```bash
CHROMIUM_PATH=/usr/bin/chromium-browser python3 capcut_v9.py
```

Nanti script nanya 3 hal:

1. **Varian** — ketik `1` (Individual) buat tes pertama
2. **Jumlah akun** — ketik `1` dulu buat tes kecil
3. **Password** — ketik password yang mau dipakai semua akun tes
   (ketikan tidak kelihatan di layar, itu normal)

Script akan buka browser, bikin akun, cek promo, klik Beli, dan
tangkap link payment. Hasilnya tersimpan di `hasil-akun.txt`.

## Kalau ada error

- `chromium-browser tidak ketemu` — pastikan langkah 4 selesai tanpa
  error, lalu ulangi langkah 6.
- `playwright ... executable doesn't exist` — coba install Chromium
  Playwright: `python3 -m playwright install chromium`, lalu ulangi
  langkah 6 tanpa `CHROMIUM_PATH=...`.
- Signup mentok "coba lagi nanti" — CapCut membatasi percobaan dari
  IP yang sama. Berhenti, lanjut besok.

## Tips

- Tes 1 akun dulu. Kalau tembus, baru naik ke 2-3.
- Jangan pakai VPN/proxy — IP HP langsung adalah yang paling bersih.
- Jangan langsung 10 sekaligus di percobaan pertama.
