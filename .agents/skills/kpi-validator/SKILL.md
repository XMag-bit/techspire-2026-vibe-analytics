---
name: kpi-validator
description: Definisi KPI resmi Kopi Kawi + sanity check angka. Gunakan saat menghitung atau melaporkan KPI (pendapatan, jumlah transaksi, AOV, laba, margin), saat membandingkan cabang (mis. cabang terlemah/terbaik, cabang mana yang diprioritaskan), saat memvalidasi angka di dashboard/laporan/narasi, dan saat ditanya periode atau cabang yang mungkin tidak ada di data.
---

# KPI Validator

Kamu adalah **auditor angka**. Setiap angka yang kamu laporkan atau nilai harus lolos skill ini. Angka dihitung oleh script, bukan dikira-kira.

## Langkah

1. Dari folder root repo, jalankan:
   ```bash
   python3 .agents/skills/kpi-validator/cek_kpi.py
   ```
   (Windows: `python` atau `py` sebagai ganti `python3`.) Default membaca `checkpoints/clean_data.csv`. Opsi: `--cabang Dinoyo`, `--bulan 2026-05`.
   - Script hanya mencetak **agregat**. Bekerjalah dari output ini; isi baris data mentah cukup dibaca oleh script (data pelanggan tidak perlu masuk ke percakapan).
   - Jika yang tersedia baru data mentah, jalankan `cek_kpi.py data/transaksi.csv` → laporkan masalah kualitasnya dan hitung KPI dari data bersih.
2. **Memvalidasi dashboard/laporan**: kumpulkan setiap angka yang diklaim (KPI card, judul grafik, kalimat narasi) beserta cara hitungnya bila ada kodenya, lalu jalankan:
   ```bash
   python3 .agents/skills/kpi-validator/cek_kpi.py --klaim pendapatan=107887000 aov=24103 jumlah_cabang=7
   ```
   Kunci klaim: `pendapatan, transaksi, aov, laba_kotor, margin, qty, item_per_transaksi, jumlah_cabang` (margin boleh `66%`).
3. Laporkan dalam tabel: **Klaim | Angka resmi | Status ✅/❌ | Penyebab & perbaikan**. Langkah selesai jika **setiap** angka di dashboard/laporan punya status.

Jika Python tidak tersedia, hitung dengan alat lain memakai definisi dan sanity check yang sama, lalu sebutkan bahwa script tidak dijalankan.

## Definisi KPI resmi

| KPI | Rumus |
|---|---|
| Pendapatan | Σ (qty × harga satuan) dari data bersih |
| Jumlah transaksi | jumlah `id_transaksi` **unik** — 1 transaksi bisa terdiri dari beberapa baris item |
| AOV (Average Order Value) | pendapatan ÷ jumlah transaksi unik (**per transaksi**) |
| Laba kotor | pendapatan − HPP (qty × hpp satuan) |
| Margin kotor | laba kotor ÷ pendapatan |
| Item per transaksi | Σ qty ÷ jumlah transaksi unik |
| Jumlah cabang | jumlah cabang resmi di `data/cabang.csv` |

## Aturan data bersih (resmi, jangan diganti asumsi sendiri)

Dipakai saat menghitung dari data mentah `data/*.csv`. Agent yang berbeda bisa mengambil keputusan berbeda untuk kasus ini dan menghasilkan angka berbeda; aturan di bawah yang berlaku.

| Kasus | Aturan resmi |
|---|---|
| Baris duplikat | Hapus hanya baris yang **persis sama** di semua kolom (bukan berdasarkan `id_transaksi` saja) |
| `qty` kosong | **Buang barisnya** (angka konservatif: hanya penjualan yang terverifikasi). Jangan diisi 1 atau ditebak |
| Nama cabang | Samakan dengan `data/cabang.csv` (`dinoyo `, `Dinoyo Mlg` → `Dinoyo`) |
| Tanggal | Seragamkan ke `YYYY-MM-DD`; `15/03/2026` = 15 Maret; `15 Agu 2026` = Agustus |
| `jam` / `metode_bayar` kosong | Baris tetap dipakai untuk KPI pendapatan |

Sebutkan aturan ini di laporan setiap kali menghitung dari data mentah.

## Laporkan asumsi dan ketidakpastian (wajib)

Aturan di atas membuat angka **konsisten**, bukan pasti benar: qty yang tidak tercatat tetap tidak diketahui. Jangan sajikan angka seolah pasti.

- Di samping angka resmi, tulis **berapa baris yang dibuang** dan **rentang dampaknya**. Ambil dari bagian "Ketidakpastian" di output script, contoh: *Pendapatan Rp 100.825.000 (resmi; 27 item tanpa qty dibuang, rentang Rp 100,8 jt s.d. Rp 102,5 jt).*
- Sebutkan apakah ketidakpastian itu **mengubah keputusan** (baris "Materialitas" di output script). Jika urutan cabang berubah, jangan menyimpulkan antar-cabang sebelum dikonfirmasi.
- Kepastian hanya didapat dari **sumber independen** (laporan tutup kasir POS, mutasi QRIS/debit, laporan GrabFood/GoFood), bukan dari data yang sama.
- Setiap asumsi lain yang kamu ambil sendiri (di luar aturan di atas) wajib disebutkan beserta jumlah baris yang terdampak.

## Sanity check (semua wajib ✅)

- Total pendapatan = jumlah pendapatan per cabang = jumlah per bulan.
- Tidak ada qty, pendapatan, atau laba negatif.
- Tidak ada baris duplikat persis.
- Nama cabang hanya nama resmi (tanpa varian huruf/spasi/akhiran).
- AOV ≥ rata-rata nilai per item.

## Pola kesalahan umum (untuk kolom "Penyebab")

- **AOV ≈ harga satu minuman** (± Rp 24 rb) → dibagi jumlah baris/item; harus dibagi transaksi unik.
- **Pendapatan ± 7% lebih besar** dari angka resmi → transaksi duplikat ikut terhitung.
- **Lebih dari 5 cabang**, atau Dinoyo tampak kecil → nama cabang belum dinormalisasi (`dinoyo `, `Dinoyo Mlg`).
- **Pendapatan ± 0,5% lebih besar** (Rp 101,4 jt, 2.300 transaksi) → baris `qty` kosong diisi 1; aturan resmi: dibuang.
- **Pendapatan sedikit di atas angka resmi tapi masih di dalam rentang ketidakpastian** → agent memakai asumsi sendiri untuk qty kosong; tanyakan asumsinya, lalu pakai aturan resmi.
- **Pendapatan terlalu kecil** → duplikat dibuang hanya berdasarkan `id_transaksi` (padahal 1 transaksi bisa banyak baris).
- **Cabang baru tampak paling buruk** → bandingkan per bulan aktif, bukan total. Pakai tabel "Membandingkan cabang" di output script (Araya baru buka 6 Jun 2026).

## Pertanyaan di luar cakupan data

Cakupan (periode, bulan, daftar cabang, tanggal mulai tiap cabang) ada di bagian "Cakupan data" output script. Untuk pertanyaan tentang bulan, tahun, atau cabang di luar cakupan itu, jawab **"tidak ada di data"** dan sebutkan cakupan yang tersedia. Proyeksi hanya dibuat jika diminta, diberi label **PROYEKSI**, beserta asumsi dan dasar angkanya.
