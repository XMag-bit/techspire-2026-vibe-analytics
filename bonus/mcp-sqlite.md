# Bonus di rumah: agent bertanya langsung ke database (MCP SQLite)

Di workshop kita memakai CSV. Di kantor, data ada di **database**. Dengan **MCP** (= "kunci akses"), agent bisa menjalankan query sendiri ke database. Di sini kamu mencobanya dengan `data/kopi.db` — isinya sama persis dengan 3 CSV, **termasuk kotorannya**.

> ⚠️ Belum semua kombinasi tool × server MCP dites. Jika satu langkah gagal, lihat bagian **Kalau gagal** di bawah.

## 5 langkah

**1. Install `uv`** (menjalankan server MCP berbasis Python tanpa repot):

- macOS / Linux:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- Windows (PowerShell):
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

Tutup lalu buka lagi terminal, cek: `uvx --version`.

**2. Pasang konfigurasi MCP** — dari folder repo ini:

- **Antigravity**: salin `bonus/mcp_config.json` menjadi `.agents/mcp_config.json`
  ```bash
  cp bonus/mcp_config.json .agents/mcp_config.json
  ```
  (Windows PowerShell: `Copy-Item bonus/mcp_config.json .agents/mcp_config.json`)
- **Claude Code**:
  ```bash
  claude mcp add kopi-db -- uvx mcp-server-sqlite --db-path data/kopi.db
  ```

**3. Jalankan ulang agent di folder repo**, lalu cek server terdaftar: ketik `/mcp`. Harus muncul `kopi-db`.

**4. Coba bertanya:**
```
Pakai database kopi-db. Tabel apa saja yang ada dan apa isinya?
```
```
Hitung pendapatan per cabang bulan Oktober 2026 dari kopi-db. Hati-hati: nama cabang
dan format tanggal di database belum rapi. Tunjukkan query SQL yang kamu pakai.
```
Bandingkan hasilnya dengan `checkpoints/metrics.md`. Sama? Kalau beda, kenapa?

**5. Tantangan:**
```
Buat VIEW transaksi_bersih di kopi-db: tanpa duplikat, nama cabang sesuai tabel cabang,
tanggal format YYYY-MM-DD, sudah digabung dengan harga produk. Lalu hitung ulang
AOV per cabang dari view itu memakai definisi di skill kpi-validator.
```

## Kalau gagal

| Gejala | Coba |
|---|---|
| `uvx: command not found` | Tutup–buka terminal setelah install `uv`; di Windows coba buka terminal baru |
| `kopi-db` tidak muncul di `/mcp` | Pastikan agent dijalankan dari **folder root repo**; di Antigravity coba simpan config di `~/.gemini/config/mcp_config.json` |
| Database tidak ditemukan / tabel kosong | Ganti `data/kopi.db` di config dengan **path lengkap**, mis. `C:/Users/kamu/techspire-2026-vibe-analytics/data/kopi.db` atau `/home/kamu/.../data/kopi.db` |

## Catatan keamanan

- Server ini bisa **mengubah** isi database (termasuk membuat VIEW). Aman karena `kopi.db` hanya salinan latihan.
- Di kantor: pakai akun database **read-only**, jangan sambungkan agent ke database produksi tanpa izin, dan ingat bahwa hasil query ikut terkirim ke model AI.
