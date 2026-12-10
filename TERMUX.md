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
git clone https://github.com/shepia155-hub/capcut-generator.git
cd capcut-generator
pip install -r requirements.txt
```

## 6. Jalanin generator (pakai layar virtual)

Script-nya jalan mode headed (browser kelihatan), tapi di proot tidak
ada layar — jadi pakai Xvfb:

```bash
python3 -m playwright install-deps chromium
apt install -y xvfb
xvfb-run -a python3 capcut_v12.py
```

`install-deps` melengkapi library sistem yang dibutuhkan Chromium
(seperti `libglib-2.0.so.0`). Jalankan sebagai perintah sendiri,
jangan di-paste gabung dengan baris lain.

Nanti script nanya 3 hal:

1. **Varian** — ketik `1` (Individual) buat tes pertama
2. **Jumlah akun** — ketik `1` dulu buat tes kecil
3. **Password** — ketik password yang mau dipakai semua akun tes
   (ketikan tidak kelihatan di layar, itu normal)

Script akan buka browser, bikin akun, cek promo, klik Beli, dan
tangkap link payment. Hasilnya tersimpan di `hasil-akun.txt`.

## Kalau ada error

- `libatomic.so.1 ... No such file` — `apt install -y libatomic1`,
  lalu ulangi langkah 6.
- `chromium-browser ... requires the chromium snap` — jangan pakai
  `CHROMIUM_PATH=/usr/bin/chromium-browser`; Chromium sistem di Ubuntu
  24.04 cuma stub snap. Pakai Chromium bawaan Playwright (langkah 6).
- `Failed to install browser dependencies ... Invalid installation
  targets` — perintah `install-deps` ke-paste gabung dengan perintah
  lain. Jalanin sendirian di baris sendiri.
- Chooser `Lanjutkan dengan alamat email` timeout — v10 sudah menunggu
  sampai 30 detik dan mencetak judul + URL + daftar tombol halaman.
  Kirim output itu supaya bisa didiagnosa.

## Tips

- Tes 1 akun dulu. Kalau tembus, baru naik ke 2-3.
- Jangan pakai VPN/proxy — IP HP langsung adalah yang paling bersih.
- Jangan langsung 10 sekaligus di percobaan pertama.
