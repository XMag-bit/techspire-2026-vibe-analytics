#!/usr/bin/env python3
"""Hitung KPI resmi Kopi Kawi + sanity check. Output hanya AGREGAT (tidak menampilkan baris data).

Pakai (dari folder repo workshop):
  python3 .agents/skills/kpi-validator/cek_kpi.py                         # default: checkpoints/clean_data.csv
  python3 .agents/skills/kpi-validator/cek_kpi.py --cabang Dinoyo --bulan 2026-05
  python3 .agents/skills/kpi-validator/cek_kpi.py --klaim pendapatan=107000000 aov=24500 jumlah_cabang=7
  python3 .agents/skills/kpi-validator/cek_kpi.py data/transaksi.csv     # mode MENTAH: cek kualitas data

Hanya library bawaan Python. Exit code 1 jika ada cek/klaim yang gagal.
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Selisih yang masih dianggap sama = hanya pembulatan (mis. "Rp 100,8 jt"). Jangan dilonggarkan:
# keputusan pembersihan yang berbeda (mis. qty kosong diisi 1) hanya menggeser total ±0,5%.
TOLERANSI = {"margin": 0.006}   # margin: selisih absolut 0,6 poin (boleh tulis "66%")
TOLERANSI_DEFAULT = 0.002       # lainnya: selisih relatif 0,2%
LABEL = {
    "pendapatan": "Total pendapatan", "transaksi": "Jumlah transaksi", "aov": "AOV",
    "laba_kotor": "Laba kotor", "margin": "Margin kotor", "qty": "Item terjual",
    "item_per_transaksi": "Item per transaksi", "jumlah_cabang": "Jumlah cabang",
}


def rp(v):
    return "Rp " + f"{v:,.0f}".replace(",", ".")


def tampil(k, v):
    if k == "margin":
        return f"{v * 100:.1f}%"
    if k in ("pendapatan", "laba_kotor", "aov"):
        return rp(v)
    if k == "item_per_transaksi":
        return f"{v:.2f}"
    return f"{v:,.0f}".replace(",", ".")


def baca(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kpi(rows):
    pend = sum(int(r["pendapatan"]) for r in rows)
    laba = sum(int(r["laba_kotor"]) for r in rows)
    qty = sum(int(r["qty"]) for r in rows)
    trx = len({r["id_transaksi"] for r in rows})
    return {"pendapatan": pend, "transaksi": trx, "aov": pend / trx if trx else 0,
            "laba_kotor": laba, "margin": laba / pend if pend else 0, "qty": qty,
            "item_per_transaksi": qty / trx if trx else 0,
            "jumlah_cabang": len({r["cabang"] for r in rows})}


def cari_data_mentah(start):
    for d in (Path.cwd() / "data", start.resolve().parent.parent / "data", start.resolve().parent):
        if (d / "transaksi.csv").exists() and (d / "produk.csv").exists():
            return d
    return None


def angka_naif(folder):
    """Angka yang muncul jika data mentah dipakai langsung (tanpa dibersihkan) — untuk diagnosis."""
    trx, harga = baca(folder / "transaksi.csv"), {p["id_produk"]: int(p["harga"]) for p in baca(folder / "produk.csv")}
    pend = sum(int(r["qty"]) * harga[r["id_produk"]] for r in trx if r["qty"].strip())
    unik, seen = [], set()
    for r in trx:
        k = tuple(r.values())
        if k not in seen:
            seen.add(k)
            unik.append(r)
    pend_unik = sum(int(r["qty"]) * harga[r["id_produk"]] for r in unik if r["qty"].strip())
    pend_q1 = sum((int(r["qty"]) if r["qty"].strip() else 1) * harga[r["id_produk"]] for r in unik)
    qty_maks = max(int(r["qty"]) for r in unik if r["qty"].strip())
    master = [c["nama_cabang"] for c in baca(folder / "cabang.csv")] if (folder / "cabang.csv").exists() else []

    def cabang_resmi(nama):
        n = nama.strip().lower()
        return next((m for m in master if n == m.lower() or n.startswith(m.lower() + " ")), nama.strip())

    ekstra_maks = defaultdict(int)  # tambahan pendapatan per cabang jika semua qty kosong = qty_maks
    for r in unik:
        if not r["qty"].strip():
            ekstra_maks[cabang_resmi(r["cabang"])] += qty_maks * harga[r["id_produk"]]
    return {"qty_maks": qty_maks, "pendapatan_qty_kosong_maks": pend_unik + sum(ekstra_maks.values()),
            "ekstra_maks_per_cabang": dict(ekstra_maks),
"baris": len(trx), "duplikat": len(trx) - len(unik), "pendapatan_dengan_duplikat": pend,
            "pendapatan_tanpa_duplikat": pend_unik, "aov_per_baris": pend / len(trx),
            "qty_kosong": sum(1 for r in unik if not r["qty"].strip()), "pendapatan_qty_kosong_1": pend_q1,
            "transaksi_qty_kosong_1": len({r["id_transaksi"] for r in unik}),
            "nama_cabang_mentah": len({r["cabang"] for r in trx})}


def mode_bersih(path, args):
    semua = baca(path)
    rows = [r for r in semua if (not args.cabang or r["cabang"].lower() == args.cabang.lower())
            and (not args.bulan or r["bulan"] == args.bulan)]
    gagal = 0
    cabang_ada = sorted({r["cabang"] for r in semua})
    bulan_ada = sorted({r["bulan"] for r in semua})

    print(f"# Cek KPI — {path}")
    print("\n## Cakupan data (jawab HANYA dalam cakupan ini)")
    print(f"- Periode: {min(r['tanggal'] for r in semua)} s.d. {max(r['tanggal'] for r in semua)} "
          f"({len(bulan_ada)} bulan: {', '.join(bulan_ada)})")
    pertama = {c: min(r["tanggal"] for r in semua if r["cabang"] == c) for c in cabang_ada}
    print(f"- Cabang ({len(cabang_ada)}): " + ", ".join(f"{c} (data mulai {pertama[c]})" for c in cabang_ada))
    print(f"- Baris: {len(semua)}")
    if args.cabang and args.cabang.lower() not in [c.lower() for c in cabang_ada]:
        print(f"\n❌ Cabang '{args.cabang}' TIDAK ADA di data. Jangan mengarang angkanya.")
        return 1
    if args.bulan and args.bulan not in bulan_ada:
        print(f"\n❌ Bulan '{args.bulan}' TIDAK ADA di data. Jangan mengarang/memperkirakan tanpa label 'proyeksi'.")
        return 1
    if not rows:
        print("\n❌ Tidak ada baris untuk filter ini (mis. cabang belum buka pada bulan tsb).")
        return 1

    filt = " · ".join(x for x in [args.cabang and f"cabang={args.cabang}", args.bulan and f"bulan={args.bulan}"] if x)
    k = kpi(rows)
    print(f"\n## KPI resmi{(' (' + filt + ')') if filt else ''}")
    for key in ("pendapatan", "transaksi", "aov", "item_per_transaksi", "laba_kotor", "margin", "qty"):
        print(f"- {LABEL[key]}: {tampil(key, k[key])}")
    aov_salah = k["pendapatan"] / len(rows)
    print(f"- (Pola SALAH yang umum) AOV per baris/item = {rp(aov_salah)} — klaim AOV mendekati angka ini "
          f"berarti dihitung per item, bukan per transaksi.")

    for dim, judul in (("cabang", "Per cabang"), ("bulan", "Per bulan")):
        if (dim == "cabang" and args.cabang) or (dim == "bulan" and args.bulan):
            continue
        grup = defaultdict(list)
        for r in rows:
            grup[r[dim]].append(r)
        print(f"\n## {judul}\n| {dim} | pendapatan | transaksi | AOV | margin |\n|---|---:|---:|---:|---:|")
        urut = sorted(grup) if dim == "bulan" else sorted(grup, key=lambda g: -kpi(grup[g])["pendapatan"])
        for g in urut:
            x = kpi(grup[g])
            print(f"| {g} | {rp(x['pendapatan'])} | {x['transaksi']} | {rp(x['aov'])} | {x['margin'] * 100:.1f}% |")
        if dim == "cabang" and len(grup) > 1:
            print("\n## Membandingkan cabang: pakai per bulan aktif (cabang baru tidak adil dibandingkan dari total)")
            print("| cabang | data mulai | bulan aktif | pendapatan per bulan aktif |\n|---|---|---:|---:|")
            per_bulan = {g: kpi(grup[g])["pendapatan"] / len({r["bulan"] for r in grup[g]}) for g in grup}
            for g in sorted(grup, key=lambda g: -per_bulan[g]):
                print(f"| {g} | {pertama[g]} | {len({r['bulan'] for r in grup[g]})} | {rp(per_bulan[g])} |")
            terendah_total = min(grup, key=lambda g: kpi(grup[g])["pendapatan"])
            terendah_bulan = min(per_bulan, key=per_bulan.get)
            if terendah_total != terendah_bulan:
                print(f"- ⚠ Terendah dari total = {terendah_total}, tetapi terendah per bulan aktif = "
                      f"{terendah_bulan}. Kesimpulan 'cabang terlemah' harus memakai per bulan aktif.")

    print("\n## Sanity check")
    cek = []
    for dim in ("cabang", "bulan"):
        grup = defaultdict(int)
        for r in rows:
            grup[r[dim]] += int(r["pendapatan"])
        cek.append((f"Total pendapatan = jumlah per {dim}", sum(grup.values()) == k["pendapatan"], ""))
    neg = [c for c in ("qty", "pendapatan", "laba_kotor") if any(int(r[c]) < 0 for r in rows)]
    cek.append(("Tidak ada nilai negatif (qty, pendapatan, laba)", not neg, ", ".join(neg)))
    dup = len(rows) - len({tuple(r.values()) for r in rows})
    cek.append(("Tidak ada baris duplikat persis", dup == 0, f"{dup} duplikat"))
    salah_hitung = sum(1 for r in rows if int(r["pendapatan"]) != int(r["qty"]) * int(r["harga_satuan"])
                       or int(r["laba_kotor"]) != int(r["pendapatan"]) - int(r["hpp_total"]))
    cek.append(("pendapatan = qty × harga, laba = pendapatan − HPP", salah_hitung == 0, f"{salah_hitung} baris"))
    aneh = [c for c in cabang_ada if c != " ".join(c.split()) or c != c.strip()]
    cek.append(("Nama cabang rapi (tanpa spasi/varian ganda)", not aneh, ", ".join(map(repr, aneh))))
    cek.append(("Semua tanggal format YYYY-MM-DD", all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["tanggal"]) for r in rows), ""))
    cek.append(("AOV ≥ rata-rata nilai per item (wajar)", k["aov"] >= aov_salah, ""))
    for nama, ok, info in cek:
        print(f"- {'✅' if ok else '❌'} {nama}{(' — ' + info) if info and not ok else ''}")
        gagal += not ok

    mentah = cari_data_mentah(path)
    if mentah:
        n = angka_naif(mentah)
        print("\n## Diagnosis: angka jika data MENTAH dipakai tanpa dibersihkan")
        print(f"- Pendapatan termasuk duplikat: {rp(n['pendapatan_dengan_duplikat'])} "
              f"({n['duplikat']} baris duplikat di data/transaksi.csv)")
        print(f"- AOV per baris dari data mentah: {rp(n['aov_per_baris'])}")
        print(f"- Jumlah 'cabang' jika nama tidak dinormalisasi: {n['nama_cabang_mentah']}")
        print(f"- Pendapatan jika {n['qty_kosong']} baris qty kosong DIISI 1 (bukan dibuang): "
              f"{rp(n['pendapatan_qty_kosong_1'])}, {n['transaksi_qty_kosong_1']} transaksi. Aturan resmi: dibuang.")

    if mentah and not args.cabang and not args.bulan and n["qty_kosong"]:
        bawah, atas = k["pendapatan"], n["pendapatan_qty_kosong_maks"]
        print(f"\n## Ketidakpastian: {n['qty_kosong']} baris qty kosong (WAJIB dilaporkan bersama angka resmi)")
        print(f"- Qty aslinya tidak tercatat, jadi tidak ada yang bisa tahu angka pastinya. Aturan resmi: dibuang "
              f"(angka konservatif, hanya penjualan yang terverifikasi).")
        print(f"- Rentang pendapatan: {rp(bawah)} (dibuang, angka resmi) s.d. {rp(atas)} (jika semua qty kosong = "
              f"{n['qty_maks']}, qty terbesar di data); selisih maks {(atas - bawah) / bawah * 100:.1f}%.")
        print(f"- Rentang transaksi: {k['transaksi']} s.d. {n['transaksi_qty_kosong_1']}.")
        grup = defaultdict(list)
        for r in semua:
            grup[r["cabang"]].append(r)
        bulan_aktif = {g: len({r["bulan"] for r in grup[g]}) for g in grup}
        min_ = {g: kpi(grup[g])["pendapatan"] / bulan_aktif[g] for g in grup}
        max_ = {g: (kpi(grup[g])["pendapatan"] + n["ekstra_maks_per_cabang"].get(g, 0)) / bulan_aktif[g] for g in grup}
        urut_min, urut_max = sorted(grup, key=lambda g: -min_[g]), sorted(grup, key=lambda g: -max_[g])
        if urut_min == urut_max:
            print(f"- ✅ Materialitas: urutan cabang per bulan aktif SAMA di kedua ujung rentang "
                  f"({' > '.join(urut_min)}). Keputusan antar-cabang tidak berubah.")
        else:
            print(f"- ⚠ Materialitas: urutan cabang BERUBAH ({' > '.join(urut_min)} vs {' > '.join(urut_max)}). "
                  f"Jangan ambil keputusan antar-cabang sebelum qty kosong dikonfirmasi ke POS/cabang.")
        print("- Cara memastikan: rekonsiliasi ke sumber independen (laporan tutup kasir POS, mutasi QRIS/debit, "
              "laporan GrabFood/GoFood). kopi.db BUKAN sumber independen (isinya sama dengan CSV).")

    if args.klaim:
        print("\n## Validasi klaim")
        print("| KPI | Klaim | Angka resmi | Status |\n|---|---:|---:|---|")
        for item in args.klaim:
            key, _, val = item.partition("=")
            key = key.strip().lower()
            if key not in k:
                print(f"| {key} | {val} | – | ❓ KPI tidak dikenal (pilihan: {', '.join(k)}) |")
                continue
            klaim = float(val.replace("%", "")) / (100 if val.endswith("%") else 1)
            resmi = k[key]
            if key in TOLERANSI:
                ok = abs(klaim - resmi) <= TOLERANSI[key]
            elif key == "jumlah_cabang":
                ok = klaim == resmi
            else:
                ok = abs(klaim - resmi) <= TOLERANSI_DEFAULT * max(abs(resmi), 1e-9)
            catatan = "✅ cocok" if ok else f"❌ selisih {((klaim - resmi) / resmi * 100):+.1f}%"
            if not ok and key == "aov" and abs(klaim - aov_salah) <= 0.05 * aov_salah:
                catatan += " — dihitung per item/baris, bukan per transaksi"
            if not ok and key == "aov" and mentah and abs(klaim - n["aov_per_baris"]) <= 0.03 * n["aov_per_baris"]:
                catatan += " — dihitung per baris dari data mentah (per item + duplikat)"
            if not ok and key == "pendapatan" and mentah and abs(klaim - n["pendapatan_dengan_duplikat"]) <= 0.01 * klaim:
                catatan += " — transaksi duplikat ikut terhitung"
            if not ok and key == "pendapatan" and mentah and abs(klaim - n["pendapatan_qty_kosong_1"]) <= 0.0005 * klaim:
                catatan += f"; {n['qty_kosong']} baris qty kosong diisi 1; aturan resmi: dibuang"
            elif not ok and key == "pendapatan" and mentah and resmi < klaim <= n["pendapatan_qty_kosong_maks"]:
                catatan += (f"; di dalam rentang ketidakpastian qty kosong, tapi bukan aturan resmi "
                            f"(dibuang). Tanyakan asumsi apa yang dipakai")
            if not ok and key == "transaksi" and mentah and klaim == n["transaksi_qty_kosong_1"]:
                catatan += "; transaksi yang hanya berisi baris qty kosong ikut dihitung"
            if not ok and key == "jumlah_cabang" and klaim > resmi:
                catatan += " — nama cabang belum dinormalisasi (1 cabang terpecah)"
            print(f"| {LABEL[key]} | {tampil(key, klaim)} | {tampil(key, resmi)} | {catatan} |")
            gagal += not ok
    return 1 if gagal else 0


def mode_mentah(path):
    rows = baca(path)
    folder = path.resolve().parent
    master = {c["nama_cabang"] for c in baca(folder / "cabang.csv")} if (folder / "cabang.csv").exists() else set()
    print(f"# Cek kualitas data MENTAH — {path}\n")
    print(f"- Baris: {len(rows)}")
    dup = len(rows) - len({tuple(r.values()) for r in rows})
    print(f"- {'❌' if dup else '✅'} Duplikat persis (semua kolom sama): {dup} baris")
    nama = Counter(r["cabang"] for r in rows)
    asing = {n: c for n, c in nama.items() if master and n not in master}
    print(f"- {'❌' if asing else '✅'} Nama cabang di luar cabang.csv: " +
          (", ".join(f"{n!r} ({c})" for n, c in asing.items()) or "tidak ada"))
    fmt = Counter("YYYY-MM-DD" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["tanggal"]) else
                  "DD/MM/YYYY" if re.fullmatch(r"\d{2}/\d{2}/\d{4}", r["tanggal"]) else
                  "DD Mon YYYY" if re.fullmatch(r"\d{2} \w{3} \d{4}", r["tanggal"]) else "lainnya" for r in rows)
    print(f"- {'❌' if len(fmt) > 1 else '✅'} Format tanggal: " + ", ".join(f"{f} ({c})" for f, c in fmt.most_common()))
    for col in rows[0]:
        kosong = sum(1 for r in rows if not r[col].strip())
        if kosong:
            print(f"- ❌ Kolom '{col}' kosong: {kosong} baris")
    print("\nKPI resmi WAJIB dihitung dari data yang sudah dibersihkan (checkpoints/clean_data.csv).")
    if (folder / "produk.csv").exists():
        n = angka_naif(folder)
        print(f"Jika dipakai mentah: pendapatan {rp(n['pendapatan_dengan_duplikat'])} (termasuk duplikat), "
              f"AOV per baris {rp(n['aov_per_baris'])}, {n['nama_cabang_mentah']} 'cabang' — semuanya SALAH.")
    return 1 if (dup or asing or len(fmt) > 1) else 0


def main():
    for aliran in (sys.stdout, sys.stderr):   # Windows: konsol cp1252 tidak mengenal simbol seperti ⚠ dan ✅
        if hasattr(aliran, "reconfigure"):
            aliran.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Hitung KPI resmi + sanity check (output agregat saja).")
    ap.add_argument("csv", nargs="?", default="checkpoints/clean_data.csv")
    ap.add_argument("--cabang")
    ap.add_argument("--bulan", help="format YYYY-MM, mis. 2026-05")
    ap.add_argument("--klaim", nargs="+", metavar="KPI=NILAI",
                    help="angka yang mau divalidasi, mis. pendapatan=107500000 aov=24500 margin=66%% jumlah_cabang=7")
    args = ap.parse_args()
    path = Path(args.csv)
    if not path.exists():
        sys.exit(f"File tidak ditemukan: {path}. Jalankan dari folder repo workshop.")
    with open(path, encoding="utf-8") as f:
        kolom = next(csv.reader(f))
    sys.exit(mode_bersih(path, args) if "pendapatan" in kolom else mode_mentah(path))


if __name__ == "__main__":
    main()
