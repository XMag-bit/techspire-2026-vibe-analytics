#!/usr/bin/env python3
"""Salin Skill dari sumber utama .agents/skills/ ke lokasi tool lain + buat ZIP untuk Claude web.

  .agents/skills/<nama>/   SUMBER UTAMA (Antigravity, OpenCode) — edit di sini saja
  .github/skills/<nama>/   salinan identik (GitHub Copilot)
  .claude/skills/<nama>/   salinan identik (Claude Code)
  skills-zip/<nama>.zip    untuk diunggah di Claude web: Plugins → Add → Upload plugin

Jalankan setiap kali isi .agents/skills/ berubah:  python3 scripts/sync_skills.py
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / ".agents" / "skills"
TUJUAN = [ROOT / ".github" / "skills", ROOT / ".claude" / "skills"]
ZIPDIR = ROOT / "skills-zip"
ABAIKAN = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def main():
    skills = sorted(p for p in SRC.iterdir() if (p / "SKILL.md").exists())
    for dst in TUJUAN:
        if dst.exists():
            shutil.rmtree(dst)
        for s in skills:
            shutil.copytree(s, dst / s.name, ignore=ABAIKAN)
        print(f"disalin ke {dst.relative_to(ROOT)}: {', '.join(s.name for s in skills)}")

    ZIPDIR.mkdir(exist_ok=True)
    for s in skills:
        z = ZIPDIR / f"{s.name}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(s.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    zf.write(f, f.relative_to(SRC))
        print(f"zip: {z.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
