"""Compile the e-Informatica version to paper/einformatica/main_eisej.pdf (needs TinyTeX/TeX Live with LuaLaTeX).

Usage: python scripts/build_pdf.py [path-to-tex-bin]. Runs make_eisej.py first, builds in a temporary folder.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
E = ROOT / "paper" / "einformatica"
BIN = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(r"C:\ProgramData\TinyTeX\bin\windows")

subprocess.run([sys.executable, str(ROOT / "scripts" / "make_eisej.py")], check=True)
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    tex = (E / "main_eisej.tex").read_text(encoding="utf8")
    tex = tex.replace("\\input{../numbers.tex}", "\\input{numbers.tex}").replace("{../figures/", "{figures/")
    (d / "main_eisej.tex").write_text(tex, encoding="utf8")
    for f in ("einformatica.cls", "IEEEtran_for_EI.bst", "EISEJ_logo.png", "ISEJ_logo.png", "by.pdf", "ORCID.pdf", "refs.bib"):
        shutil.copy2(E / f, d / f)
    shutil.copy2(ROOT / "paper" / "numbers.tex", d / "numbers.tex")
    shutil.copytree(ROOT / "paper" / "figures", d / "figures")
    lua = [str(BIN / "lualatex.exe"), "-interaction=nonstopmode", "-halt-on-error", "main_eisej.tex"]
    for step in (lua, [str(BIN / "bibtex.exe"), "main_eisej"], lua, lua):
        r = subprocess.run(step, cwd=d, capture_output=True, text=True, errors="replace")
        if r.returncode != 0 and "bibtex" not in step[0]:
            log = (d / "main_eisej.log").read_text(errors="replace")
            i = log.find("\n!")
            raise SystemExit(f"{step[0]} failed:\n{log[i:i + 1500] if i >= 0 else r.stdout[-1500:]}")
    shutil.copy2(d / "main_eisej.pdf", E / "main_eisej.pdf")
    log = (d / "main_eisej.log").read_text(errors="replace")
    warn = [l for l in log.splitlines() if "undefined" in l.lower() or "Overfull" in l]
    blg = (d / "main_eisej.blg").read_text(errors="replace") if (d / "main_eisej.blg").exists() else ""
print("wrote", E / "main_eisej.pdf")
print("warnings:", len(warn), *warn[:15], sep="\n  ")
print("bibtex:", [l for l in blg.splitlines() if "Warning" in l or "error" in l.lower()][:10])
