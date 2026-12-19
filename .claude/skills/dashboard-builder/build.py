#!/usr/bin/env python3
"""Jadikan dashboard 1 file mandiri (data + Chart.js disisipkan) untuk dibagikan / dibuka di mana saja.

Pakai:
  python3 build.py dashboard/dashboard-owner.html
  python3 build.py dashboard.html --data clean_data.csv --out dashboard-mandiri.html

Default --data: ../checkpoints/clean_data.csv relatif terhadap file HTML.
Hanya library bawaan Python.
"""
import argparse
import csv
import json
from pathlib import Path

TAG_DATA = '<script src="../checkpoints/clean_data.js"></script>'
TAG_CHART = '<script src="../vendor/chart.umd.min.js"></script>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--data")
    ap.add_argument("--out")
    a = ap.parse_args()

    src = Path(a.html).resolve()
    data = Path(a.data).resolve() if a.data else src.parent.parent / "checkpoints" / "clean_data.csv"
    out = Path(a.out) if a.out else src.with_name(src.stem + "-mandiri.html")
    html = src.read_text(encoding="utf-8")
    if TAG_DATA not in html:
        raise SystemExit(f"Tag data tidak ditemukan di {src}. File harus dibuat dari template.html.")

    with open(data, encoding="utf-8") as f:
        r = csv.reader(f)
        kolom = next(r)
        payload = {"sumber": data.name, "columns": kolom, "rows": list(r)}
    isi = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace(TAG_DATA, f'<script id="kopi-data" type="application/json">{isi}</script>')

    vendor = src.parent.parent / "vendor" / "chart.umd.min.js"
    if vendor.exists():
        html = html.replace(TAG_CHART, "<script>" + vendor.read_text(encoding="utf-8") + "</script>")
    else:
        print("Catatan: vendor/chart.umd.min.js tidak ada -> Chart.js dimuat dari CDN (butuh internet).")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Tersimpan: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
