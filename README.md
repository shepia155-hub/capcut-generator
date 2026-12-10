# CapCut Generator (tes)

Script tes supervised buat bikin akun CapCut, cek promo, dan tangkap link
payment. Bukan buat produksi massal.

## Yang dilakukan script

- Bikin akun CapCut baru pakai email sekali pakai (emailqu.com)
- Isi tanggal lahir acak (1995-2000), ambil kode OTP otomatis dari inbox
- Buka popup upgrade, cek harga promo
- Kalau promo ada, klik **Beli** dan tangkap URL checkout sebagai `link_payment`
- Tidak masukin data bayar, tidak menyelesaikan pembelian, tidak klaim kredit

## Varian

1. **Individual** — Pro Rp14.500 (promo bulan pertama)
2. **Team Head 2 Seat** — total sekitar Rp34.500
3. **Team Head 5 Seat** — total sekitar Rp86.000

## Jumlah

Maksimal **10 akun per jalan**. Akun dibuat satu per satu, ada jeda acak
30-60 detik antar akun.

## Cara jalanin

### PC (Windows/Linux)

```bash
pip install -r requirements.txt
python -m playwright install chromium
python capcut_v14.py
```

### Termux (HP Android, via proot Ubuntu)

```bash
pkg install proot-distro
proot-distro install ubuntu
proot-distro login ubuntu
```

Di dalam Ubuntu:

```bash
apt update && apt install -y python3 python3-pip git
apt install -y libatomic1
pip install -r requirements.txt
python3 -m playwright install chromium
python3 -m playwright install-deps chromium
apt install -y xvfb
xvfb-run -a python3 capcut_v14.py
```

Detail langkah Termux ada di `TERMUX.md`. `chromium-browser` sistem
tidak dipakai — di Ubuntu 24.04 itu cuma stub snap.

## Password

Password ditanya 1x di awal jalan (atau lewat variabel `CAPCUT_PASSWORD`),
dipakai sama untuk semua akun tes. Password **tidak** ditulis ke file hasil.

## Hasil

`hasil-akun.txt` — format per baris:

```
varian | email | link_payment | status
```

Screenshot per akun: `hasil-<n>.png`.

## Catatan

- Audit 10 Des 2026: chooser signup tidak muncul di Termux bukan karena
  diblokir CapCut — CapCut me-redirect `/signup` ke `/id-id/signup`,
  dan Playwright tanpa locale Indonesia tidak ke-redirect (halaman tetap
  Inggris, chooser tidak ketemu). v12 memperbaikinya: locale `id-ID` +
  timezone Asia/Jakarta, buka langsung `/id-id/signup`, plus diagnostik
  (screenshot, console log, request gagal) saat chooser gagal.
- Hasil jalan v12 (10 Des sore): redirect BERHASIL (URL `/id-id/signup`,
  judul "Daftar - CapCut"), TAPI chooser tetap tidak muncul. Diagnostik:
  Pageerror 0, Response >=400 0, request gagal cuma tombol Google (GSI)
  + gambar ibyteimg + pixel iklan (CSP) — semua noise, bukan JS CapCut.
  Dugaan tersisa: deteksi otomasi, opsi chooser bukan elemen `<button>`,
  atau chooser menunggu script Google. Diagnosa lanjut:
  `diagnosa_signup.py` (dump DOM, cek `navigator.webdriver`, iframe).
- v13 (10 Des sore): percobaan stealth — hapus spoof UA (UA palsu
  Chrome 131 ketahuan beda sama client hints Chromium 159 asli), tambah
  init script (sembunyikan `navigator.webdriver`, plugin palsu,
  `window.chrome`). Kalau chooser tetap gagal, diagnostik ikut mencetak
  nilai `navigator.webdriver`, elemen 'Lanjutkan', dan daftar iframe.
- v14 (10 Des sore): AKAR MASALAH KETEMU dari diagnostik v13 — chooser
  ADA dan TERLIHAT, tapi teksnya dibungkus <SPAN> (bukan <button>),
  jadi selector `button:has-text(...)` tidak pernah bisa ketemu sejak
  v9. Stealth v13 BUKAN penyebab dan BUKAN solusi (webdriver: None —
  patch jalan, tapi bukan itu masalahnya). v14 ganti SEMUA klik di
  alur signup ke selector teks tanpa tag (`text='...'`): chooser,
  Lanjutkan, Daftar, Buka CapCut, Skip, Tingkatkan, Beli.
- Akun baru tidak selalu dapat harga promo — cek kolom status.
  Akun tanpa promo harganya Pro Rp144.000, jadi tidak cocok dijual Rp25.000.
- CapCut bisa memblokir klik **Beli** pada akun baru ("aktivitas tidak biasa"),
  terutama dari IP datacenter/VM. Kalau ke-block, jangan diulang-ulang —
  tunggu 12-24 jam atau coba dari HP/device asli.
- Harga promo bulan pertama Rp14.500, bulan kedua normal Rp144.000 dan
  auto-renew — batalkan sebelum renewal kalau tidak mau lanjut.
