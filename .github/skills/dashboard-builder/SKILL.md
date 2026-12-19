---
name: dashboard-builder
description: Membuat dashboard HTML interaktif (KPI card, grafik, tabel, filter) dari data penjualan Kopi Kawi memakai template siap pakai. Gunakan saat diminta membuat atau mengubah dashboard, grafik, atau visualisasi — termasuk untuk persona Owner, Marketing, atau Operasional.
---

# Dashboard Builder

Template `template.html` (di folder skill ini) sudah berisi tampilan, Chart.js, dan **mesin hitung dengan definisi KPI resmi**. Tugasmu hanya **mengisi blok `CONFIG`** — hemat token dan angka pasti konsisten.

## Langkah

1. **Salin template** ke folder `dashboard/` di root repo (path data & Chart.js di template bergantung pada lokasi ini):
   ```bash
   cp .agents/skills/dashboard-builder/template.html dashboard/dashboard-owner.html
   ```
   Nama file: `dashboard-<persona>.html`. Windows PowerShell: `Copy-Item` dengan argumen yang sama.
2. **Edit hanya blok `CONFIG`** (di antara garis `KONFIGURASI — UBAH HANYA BLOK INI`). Pilih isi dari katalog di bawah. Mesin di bawahnya tetap utuh; semua angka dihitung mesin dari `checkpoints/clean_data.csv`.
   - Brief dasar: **3 KPI, 2 grafik, 1 tabel, 1 filter**. Contoh lengkap per persona: [contoh-persona.md](contoh-persona.md).
   - `cerita` (What / So What / Now What) diisi hanya jika pengguna meminta narasi; setiap angka di dalamnya divalidasi dulu dengan skill `kpi-validator`.
3. **Periksa**: buka file di browser (atau minta pengguna double-click). Banner merah di atas = ada isi `CONFIG` yang tidak dikenal; pesannya menyebut pilihan yang valid — perbaiki lalu muat ulang.
4. **Laporkan**: path file, isi dashboard (KPI, grafik, tabel, filter) dan alasannya untuk persona tsb., serta cara membukanya (double-click file).

## Katalog CONFIG

```js
const CONFIG = {
  judul: "…", subjudul: "…",
  kpi: ["pendapatan", "laba_kotor", "margin"],          // ukuran atau KPI khusus
  grafik: [ { judul, dimensi, ukuran, tipe, top?, seri?, top_seri? } ],
  tabel: { judul, dimensi, kolom: [ukuran…], urut?, top? },   // boleh array beberapa tabel
  filter: ["cabang"],                                   // dimensi
  cerita: null                                          // atau { what, so_what, now_what }
};
```

| Jenis | Pilihan |
|---|---|
| **ukuran** | `pendapatan`, `laba_kotor`, `hpp`, `transaksi`, `qty`, `aov`, `margin`, `item_per_transaksi` |
| **KPI khusus** | `produk_terlaris`, `cabang_terbaik`, `jam_tersibuk`, `hari_tersibuk`, `kategori_terbesar` |
| **dimensi** | `bulan`, `tanggal`, `hari`, `jam`, `cabang`, `tipe_cabang`, `produk`, `kategori`, `kanal`, `metode_bayar` |
| **tipe grafik** | `line`, `bar`, `barh` (bar horizontal, cocok untuk produk), `doughnut`, `pie` |

- `ukuran` grafik boleh array (mis. `["pendapatan", "laba_kotor"]`); format berbeda (Rp vs %) otomatis memakai sumbu kanan.
- `seri`: dimensi kedua jadi beberapa garis/batang (mis. `dimensi: "bulan", seri: "cabang"`), `ukuran` tunggal.
- `top_seri`: jumlah seri yang tampil, bawaan **6 terbesar**; sisanya tidak digambar. Untuk tren per produk (`seri: "produk"`) pakai `top_seri: 10` atau tambah filter `kategori`/`produk`, lalu sebutkan ke pengguna produk mana yang tidak tampil. Produk yang sedang naik bisa berada di luar 6 terbesar.
- `top`: batasi jumlah kategori (mis. 10 produk teratas). Dimensi waktu (`bulan`, `tanggal`, `hari`, `jam`) otomatis urut kronologis; lainnya urut nilai terbesar.

Permintaan di luar katalog (jenis grafik lain, data lain): jelaskan batas template ke pengguna dan tawarkan opsi terdekat dari katalog.

## Tanpa repo lokal (mis. Claude web)

Unggah `clean_data.csv`, salin template ke folder kerja, isi `CONFIG`, lalu jadikan 1 file mandiri:
```bash
python3 build.py dashboard-owner.html --data clean_data.csv --out dashboard-owner-mandiri.html
```
`build.py` (di folder skill ini) menyisipkan data ke dalam HTML. Berikan file hasilnya ke pengguna. Di repo lokal, perintah yang sama juga dipakai untuk membuat versi yang bisa dikirim ke orang lain.
