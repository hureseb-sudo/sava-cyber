"""Insère le plan SVG dans la page d'accueil : python outils-dev/assembler.py"""
from pathlib import Path
import subprocess, sys
ici = Path(__file__).parent
plan = subprocess.run([sys.executable, str(ici / "plan_fort.py")], capture_output=True, text=True, check=True).stdout.strip()
(ici.parent / "site" / "index.html").write_text((ici / "index.source.html").read_text(encoding="utf-8").replace("{{PLAN}}", plan), encoding="utf-8")
