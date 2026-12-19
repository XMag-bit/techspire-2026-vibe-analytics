# Vibe Analytics: Dari Data Mentah ke Keputusan dengan AI Agent

Materi workshop **BNCC TechSpire 2026** (19 Des 2026) · Jonathan Evan — BlockDev Leads Surabaya

> **Chatbot menjawab, agent mengerjakan — tapi kamu tetap yang bertanggung jawab atas hasilnya.**

Kamu akan memakai AI agent untuk mengolah data penjualan **Kopi Kawi** (jaringan kedai kopi fiktif di Malang, Jan–Nov 2026): membersihkan data, menghitung KPI, membuat dashboard, lalu menceritakan insight-nya.

---

## Submisi Hands-on: Dashboard Owner Kopi Kawi

**Persona:** Owner
**Pertanyaan bisnis:** Cabang dan bulan mana yang laba kotornya paling besar? Apakah margin stabil?
**Keputusan yang dibawa ke rapat:** Cabang mana yang diprioritaskan (atau dievaluasi) tahun 2027?

**File dashboard:** [`dashboard/dashboard-owner.html`](dashboard/dashboard-owner.html)

Isi dashboard:

- **3 KPI card:** laba kotor (utama), total pendapatan, margin kotor.
- **2 grafik:** pendapatan & laba kotor per bulan (garis); laba kotor per cabang (batang tegak).
- **1 tabel:** ringkasan per cabang - pendapatan, laba kotor, margin, bulan aktif, pendapatan per bulan aktif, transaksi, AOV.
- **Filter:** bulan dan cabang. Papan 3D di atas grafik menampilkan laba kotor tiap cabang tiap bulan; bisa diputar (drag / tombol panah), di-zoom dengan scroll, dan hanya menampilkan cabang yang dipilih.

Cara buka: dari root repo jalankan `python3 -m http.server 8000`, lalu buka
`http://localhost:8000/dashboard/dashboard-owner.html` (dashboard memuat `vendor/` dan `checkpoints/`, jadi file harus tetap di dalam repo).

### Keputusan: What → So What → Now What

**What - apa yang terlihat di data.**
Jan–Nov 2026: pendapatan Rp 100.825.000, laba kotor Rp 66.871.000, margin 66,3%. Tren bulanan cenderung naik: pendapatan Rp 8.554.000 di Januari menjadi Rp 10.701.000 di November, dengan puncak Rp 12.505.000 di September.

**So What - kenapa ini penting.**
Margin stabil 66,0–66,9% tiap bulan, jadi pertumbuhan laba terutama datang dari volume penjualan, bukan margin. Perbandingan yang adil per bulan aktif membalik urutan: Araya yang totalnya terkecil justru Rp 1.826.000 per bulan aktif (6 bulan aktif sejak 6 Juni 2026), sedangkan Sawojajar hanya Rp 1.281.636 per bulan aktif (11 bulan) - cabang terlemah adalah Sawojajar, bukan Araya.

**Now What - apa yang dilakukan, di mana, kapan.**
Di rapat Rencana 2027, evaluasi Sawojajar lebih dulu pada Q1 2027: tinjau harga/menu lokal, jam operasional, dan beban stafnya sebelum menambah investasi. Untuk semua keputusan cabang, pakai pendapatan per bulan aktif (atau per kursi), bukan total - Araya baru buka 6 Juni 2026 sehingga totalnya selalu tampak kecil.

### Bukti validasi kpi-validator

Semua angka dihitung dengan definisi resmi skill `kpi-validator` dari `checkpoints/clean_data.csv`
(periode 1 Jan–30 Nov 2026, 5 cabang, 4.154 baris, 2.295 transaksi unik).

```bash
python3 .agents/skills/kpi-validator/cek_kpi.py --klaim pendapatan=100825000 laba_kotor=66871000 margin=66.3% transaksi=2295 aov=43932
```

| KPI | Klaim | Angka resmi | Status |
|---|---:|---:|---|
| Total pendapatan | Rp 100.825.000 | Rp 100.825.000 | ✅ cocok |
| Laba kotor | Rp 66.871.000 | Rp 66.871.000 | ✅ cocok |
| Margin kotor | 66,3% | 66,3% | ✅ cocok |
| Jumlah transaksi | 2.295 | 2.295 | ✅ cocok |
| AOV | Rp 43.932 | Rp 43.932 | ✅ cocok |

Laba kotor per cabang (dicek dengan `--cabang <nama> --klaim laba_kotor=<nilai>`):

| Cabang | Klaim = angka resmi | Status |
|---|---:|---|
| Dinoyo | Rp 19.564.500 | ✅ |
| Soekarno Hatta | Rp 16.494.000 | ✅ |
| Kayutangan | Rp 14.224.500 | ✅ |
| Sawojajar | Rp 9.347.500 | ✅ |
| Araya | Rp 7.240.500 | ✅ |

Angka per bulan yang dipakai di cerita (`--bulan <YYYY-MM> --klaim ...`):

| Klaim | Angka resmi | Status |
|---|---:|---|
| Pendapatan Januari 2026 | Rp 8.554.000 | ✅ |
| Pendapatan September 2026 | Rp 12.505.000 | ✅ |
| Pendapatan November 2026 | Rp 10.701.000 | ✅ |
| Margin terendah (September) | 66,0% | ✅ |
| Margin tertinggi (Februari) | 66,9% | ✅ |

Perbandingan cabang per bulan aktif (output resmi `cek_kpi.py`):

| Cabang | Data mulai | Bulan aktif | Pendapatan per bulan aktif |
|---|---|---:|---:|
| Dinoyo | 2026-01-01 | 11 | Rp 2.687.091 |
| Soekarno Hatta | 2026-01-01 | 11 | Rp 2.264.000 |
| Kayutangan | 2026-01-01 | 11 | Rp 1.937.182 |
| Araya | 2026-06-06 | 6 | Rp 1.826.000 |
| Sawojajar | 2026-01-02 | 11 | Rp 1.281.636 |

⚠️ Terendah dari total = Araya, tetapi terendah per bulan aktif = Sawojajar - kesimpulan "cabang terlemah" wajib memakai per bulan aktif.

**Ketidakpastian:** angka resmi bersifat konservatif karena 27 baris tanpa `qty` dibuang (aturan resmi). Rentang pendapatan Rp 100,8 jt–Rp 102,5 jt (±1,6%) dan 2.295–2.300 transaksi; urutan cabang per bulan aktif sama di kedua ujung rentang, jadi keputusan tidak berubah. Kepastian penuh hanya dari rekonsiliasi ke sumber independen (tutup kasir POS, mutasi QRIS/debit, laporan GrabFood/GoFood).

---

## Mulai

1. **Unduh repo ini**: tombol hijau **Code → Download ZIP**, lalu ekstrak.
2. **Buka terminal di folder hasil ekstrak**
   - Pastikan folder yang dibuka langsung berisi `README.md` dan folder `data`. Di Windows, hasil ekstrak sering berupa folder di dalam folder; masuk ke folder yang paling dalam.
   - Windows: buka folder di File Explorer → klik kanan area kosong → **Open in Terminal**. Kalau tidak ada (Windows 10): **Shift + klik kanan → Open PowerShell window here**
   - macOS: klik kanan folder di Finder → **Services → New Terminal at Folder**
   - Linux: klik kanan di folder → **Open in Terminal**
3. **Jalankan agent**: ketik `agy` lalu Enter. Prompt siap salin ada di [`prompts/kartu-prompt.md`](prompts/kartu-prompt.md).

Hands-on tidak butuh Python atau Node.js — cukup agent dan browser.

## Pilih jalur

| Jalur | Untuk siapa | Cara |
|---|---|---|
| **A. Antigravity CLI (`agy`)** — utama | Login Gmail pribadi, usia 18+ | Jalankan `agy` di folder repo. Skill terbaca otomatis dari `.agents/skills/` (cek: `/skills`) |
| **B. Claude web (gratis)** — cadangan | Antigravity error / kuota habis | Unggah kedua ZIP di `skills-zip/` lewat menu **Plugins**, lalu unggah `checkpoints/clean_data.csv` di chat. Langkah lengkap: bagian *Jalur cadangan* di [`prompts/kartu-prompt.md`](prompts/kartu-prompt.md) |
| **C. GitHub Copilot (VS Code, agent mode)** | Usia di bawah 18, atau sudah terbiasa VS Code | Buka folder repo di VS Code; Skill terbaca dari `.github/skills/` |
| **D. Tanpa AI** | Semua jalur gagal | Buka `dashboard/contoh-owner.html` di text editor, ubah blok `CONFIG`, buka di browser |

⚠️ **Kuota Antigravity gratis sangat terbatas (mingguan).** Simpan untuk Sesi 6. Cek sisa kuota: `agy usage`.

## Isi folder

| Path | Isi |
|---|---|
| `data/` | Data **mentah & kotor**: `transaksi.csv`, `produk.csv`, `cabang.csv`, dan `kopi.db` (SQLite, isi sama) |
| `checkpoints/clean_data.csv` | Data bersih hasil Sesi 4 (`clean_data.js` = versi yang dibaca dashboard) |
| `checkpoints/metrics.md` | KPI resmi hasil Sesi 5 |
| `.agents/skills/` | Skill **`kpi-validator`** (definisi KPI + sanity check) dan **`dashboard-builder`** (template dashboard) |
| `.github/skills/`, `.claude/skills/` | Salinan identik Skill untuk Copilot dan Claude Code |
| `skills-zip/` | Skill dalam bentuk ZIP untuk diunggah ke Claude web |
| `dashboard/` | Tempat dashboard buatanmu (+ `contoh-owner.html`) |
| `studi-kasus.pdf` | Studi kasus hands-on Sesi 6: Rapat Rencana 2027 Kopi Kawi |
| `prompts/kartu-prompt.md` | Prompt siap salin per sesi |
| `bonus/mcp-sqlite.md` | Bonus di rumah: agent bertanya langsung ke database lewat MCP |
| `scripts/sync_skills.py` | Menyalin Skill ke semua folder agent (untuk pengelola) |
| `vendor/` | Chart.js 4.4.7 (MIT) agar dashboard jalan offline |

## Kamus data

**`transaksi.csv`** — 1 baris = 1 produk dalam 1 transaksi (1 transaksi bisa beberapa baris)

| Kolom | Isi |
|---|---|
| `id_transaksi` | ID struk, mis. `TRX000123` |
| `tanggal` | ⚠️ format campur: `2026-03-15`, `15/03/2026` (hari/bulan), `15 Mar 2026` |
| `jam` | `HH:MM` (ada yang kosong) |
| `cabang` | nama cabang (bandingkan dengan `cabang.csv`) |
| `id_produk` | relasi ke `produk.csv` |
| `qty` | jumlah (ada yang kosong) |
| `metode_bayar` | QRIS / Tunai / Debit / Aplikasi (ada yang kosong) |
| `kanal` | Dine-in / Takeaway / GoFood / GrabFood |

⚠️ Ini data mentah dari kasir (POS), **belum dibersihkan**. Periksa dulu sebelum menghitung.

**`produk.csv`**: `id_produk, nama_produk, kategori (Kopi/Non-Kopi/Makanan), harga, hpp` (harga pokok per item)
**`cabang.csv`**: `id_cabang, nama_cabang, area, tipe_lokasi (Kampus/Wisata/Perumahan), tanggal_buka, kapasitas_kursi`

## Keamanan data

Data di repo ini **sintetis** (dibuat program, bukan data asli) — aman diunggah ke tool AI mana pun. Untuk data sungguhan: matikan setelan training di tool gratis, jangan unggah data pribadi/rahasia ke tool yang tidak disetujui kantor, dan cukup kirim skema + sampel atau biarkan agent menghitung secara lokal sehingga model hanya melihat agregat (UU PDP No. 27/2022).

## Untuk pengelola repo

Edit Skill hanya di `.agents/skills/`, lalu salin ke folder agent lain dan `skills-zip/`:

```bash
python3 scripts/sync_skills.py     # .agents/skills → .github/skills, .claude/skills, skills-zip/
```
