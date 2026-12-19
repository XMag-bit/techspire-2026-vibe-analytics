# metrics.md — Checkpoint Sesi 5 (Metrics Building)

> Dihitung dari `checkpoints/clean_data.csv` dengan definisi resmi Skill `kpi-validator`. Dibuat otomatis.

## Cakupan data

- Periode: **1 Jan – 30 Nov 2026** (11 bulan).
- Cabang: **5** — Dinoyo, Soekarno Hatta, Kayutangan, Sawojajar, Araya. Araya buka 6 Jun 2026 (tidak ada data Jan–Mei).
- 4.154 baris item · 2.295 transaksi unik.
- Sumber: data yang sudah dibersihkan di Sesi 4 (`checkpoints/clean_data.csv`).

## Definisi KPI resmi

| KPI | Rumus |
|---|---|
| Pendapatan | Σ (qty × harga satuan) |
| Jumlah transaksi | jumlah `id_transaksi` **unik** (1 transaksi bisa berisi beberapa baris item) |
| AOV (Average Order Value) | pendapatan ÷ jumlah transaksi unik — **per transaksi, bukan per item** |
| Laba kotor | pendapatan − HPP (qty × hpp satuan) |
| Margin kotor | laba kotor ÷ pendapatan |
| Item per transaksi | Σ qty ÷ jumlah transaksi unik |

## Ringkasan Jan–Nov 2026

| KPI | Nilai |
|---|---:|
| Total pendapatan | Rp 100.825.000 |
| Jumlah transaksi | 2.295 |
| AOV | Rp 43.932 |
| Item per transaksi | 2,12 |
| Laba kotor | Rp 66.871.000 |
| Margin kotor | 66,3% |

## Per cabang

| Cabang | Pendapatan | Porsi | Transaksi | AOV | Margin | Bulan aktif | Pendapatan/bulan aktif |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dinoyo | Rp 29.558.000 | 29,3% | 677 | Rp 43.660 | 66,2% | 11 | Rp 2.687.091 |
| Soekarno Hatta | Rp 24.904.000 | 24,7% | 568 | Rp 43.845 | 66,2% | 11 | Rp 2.264.000 |
| Kayutangan | Rp 21.309.000 | 21,1% | 467 | Rp 45.630 | 66,8% | 11 | Rp 1.937.182 |
| Sawojajar | Rp 14.098.000 | 14,0% | 329 | Rp 42.851 | 66,3% | 11 | Rp 1.281.636 |
| Araya | Rp 10.956.000 | 10,9% | 254 | Rp 43.134 | 66,1% | 6 | Rp 1.826.000 |
| **Total** | **Rp 100.825.000** | 100% | **2295** | **Rp 43.932** | **66,3%** | | |

## Per bulan

| Bulan | Pendapatan | Transaksi | AOV |
|---|---:|---:|---:|
| Jan 2026 | Rp 8.554.000 | 200 | Rp 42.770 |
| Feb 2026 | Rp 5.221.000 | 133 | Rp 39.256 |
| Mar 2026 | Rp 6.941.000 | 159 | Rp 43.654 |
| Apr 2026 | Rp 7.897.000 | 179 | Rp 44.117 |
| Mei 2026 | Rp 8.629.000 | 193 | Rp 44.710 |
| Jun 2026 | Rp 9.718.000 | 217 | Rp 44.783 |
| Jul 2026 | Rp 9.630.000 | 204 | Rp 47.206 |
| Agu 2026 | Rp 10.313.000 | 235 | Rp 43.885 |
| Sep 2026 | Rp 12.505.000 | 270 | Rp 46.315 |
| Okt 2026 | Rp 10.716.000 | 263 | Rp 40.745 |
| Nov 2026 | Rp 10.701.000 | 242 | Rp 44.219 |

## Produk (urut pendapatan)

| Produk | Kategori | Item terjual | Pendapatan | Margin |
|---|---|---:|---:|---:|
| Kopi Susu Gula Aren | Kopi | 772 | Rp 16.984.000 | 65,9% |
| Cappuccino | Kopi | 364 | Rp 9.100.000 | 66,0% |
| Caffe Latte | Kopi | 359 | Rp 8.975.000 | 66,0% |
| Americano | Kopi | 414 | Rp 7.452.000 | 72,2% |
| Matcha Latte | Non-Kopi | 254 | Rp 6.858.000 | 61,1% |
| Es Kopi Susu Pandan | Kopi | 278 | Rp 6.672.000 | 66,7% |
| Kentang Goreng | Makanan | 358 | Rp 6.444.000 | 63,9% |
| V60 Arabika Dampit | Kopi | 226 | Rp 6.328.000 | 67,9% |
| Pisang Goreng Madu | Makanan | 389 | Rp 5.835.000 | 66,7% |
| Cokelat Panas | Non-Kopi | 232 | Rp 5.104.000 | 65,9% |
| Roti Bakar Cokelat Keju | Makanan | 244 | Rp 4.880.000 | 65,0% |
| Croissant | Makanan | 209 | Rp 4.598.000 | 54,5% |
| Teh Tarik | Non-Kopi | 209 | Rp 3.762.000 | 72,2% |
| Lemon Tea | Non-Kopi | 201 | Rp 3.216.000 | 75,0% |
| Kopi Tubruk Robusta Dampit | Kopi | 206 | Rp 2.472.000 | 70,8% |
| Espresso | Kopi | 143 | Rp 2.145.000 | 70,0% |

## Operasional

- Jam tersibuk (jumlah transaksi): 19:00 (241), 20:00 (224), 17:00 (178)
- Transaksi per hari: Senin 348, Selasa 276, Rabu 329, Kamis 324, Jumat 318, Sabtu 354, Minggu 346

### Transaksi per jam

| Jam | Transaksi |
|---|---:|
| 07:00 | 94 |
| 08:00 | 110 |
| 09:00 | 117 |
| 10:00 | 142 |
| 11:00 | 155 |
| 12:00 | 135 |
| 13:00 | 115 |
| 14:00 | 101 |
| 15:00 | 151 |
| 16:00 | 174 |
| 17:00 | 178 |
| 18:00 | 165 |
| 19:00 | 241 |
| 20:00 | 224 |
| 21:00 | 161 |
| 22:00 | 7 |

25 transaksi tidak punya catatan jam, jadi tidak masuk tabel ini.

### Per kanal

| Kanal | Pendapatan | Porsi | Transaksi |
|---|---:|---:|---:|
| Dine-in | Rp 51.314.000 | 50,9% | 1173 |
| Takeaway | Rp 23.683.000 | 23,5% | 535 |
| GoFood | Rp 13.789.000 | 13,7% | 316 |
| GrabFood | Rp 12.039.000 | 11,9% | 271 |
