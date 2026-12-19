# Contoh CONFIG per persona

Titik awal; sesuaikan dengan permintaan pengguna. Semua memenuhi brief dasar (3 KPI, 2 grafik, 1 tabel, 1 filter).

## Owner — fokus profit

```js
const CONFIG = {
  judul: "Dashboard Owner — Kopi Kawi",
  subjudul: "Jan–Nov 2026 · Fokus: pendapatan & laba",
  kpi: ["pendapatan", "laba_kotor", "margin"],
  grafik: [
    { judul: "Pendapatan & laba kotor per bulan", dimensi: "bulan", ukuran: ["pendapatan", "laba_kotor"], tipe: "line" },
    { judul: "Laba kotor per cabang", dimensi: "cabang", ukuran: "laba_kotor", tipe: "bar" }
  ],
  tabel: { judul: "Ringkasan per cabang", dimensi: "cabang", kolom: ["pendapatan", "laba_kotor", "margin", "transaksi", "aov"] },
  filter: ["bulan"],
  cerita: null
};
```

## Marketing — fokus produk & promo

```js
const CONFIG = {
  judul: "Dashboard Marketing — Kopi Kawi",
  subjudul: "Jan–Nov 2026 · Fokus: produk & tren kategori",
  kpi: ["produk_terlaris", "aov", "item_per_transaksi"],
  grafik: [
    { judul: "10 produk terlaris (item terjual)", dimensi: "produk", ukuran: "qty", tipe: "barh", top: 10 },
    { judul: "Item terjual per bulan per kategori", dimensi: "bulan", seri: "kategori", ukuran: "qty", tipe: "line" }
  ],
  tabel: { judul: "Performa produk", dimensi: "produk", kolom: ["qty", "pendapatan", "margin"], urut: "pendapatan" },
  filter: ["cabang"],
  cerita: null
};
```

## Operasional — fokus jam ramai & cabang

```js
const CONFIG = {
  judul: "Dashboard Operasional — Kopi Kawi",
  subjudul: "Jan–Nov 2026 · Fokus: jam ramai & beban cabang",
  kpi: ["transaksi", "jam_tersibuk", "hari_tersibuk"],
  grafik: [
    { judul: "Transaksi per jam", dimensi: "jam", ukuran: "transaksi", tipe: "bar" },
    { judul: "Transaksi per hari", dimensi: "hari", seri: "cabang", ukuran: "transaksi", tipe: "bar" }
  ],
  tabel: { judul: "Beban per cabang", dimensi: "cabang", kolom: ["transaksi", "qty", "item_per_transaksi", "aov"], urut: "transaksi" },
  filter: ["cabang"],
  cerita: null
};
```
