"""Build the Zenodo deposit folder dist/zenodo/ and dist/zenodo.zip from the current results.

Government notices are not redistributed (see dataset/README.md); only links, archive URLs and hashes are included.
The human-check key and package are left out so they stay usable for a blind check.
"""
import csv
import hashlib
import pathlib
import re
import shutil
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "zenodo"
OUT.mkdir(parents=True, exist_ok=True)
for child in OUT.iterdir():  # empty the folder (it may be open in another program, so it is not deleted)
    shutil.rmtree(child) if child.is_dir() else child.unlink()
R = ROOT / "results"

# Same layout as the project folder, so reproduce.py and the paper's paths work in a fresh extraction.
COPY = {"reproduce.py": ROOT / "reproduce.py",
        "requirements.txt": ROOT / "requirements.txt", "paper/numbers.tex": ROOT / "paper" / "numbers.tex"}
for name in ("notice_dates.csv", "notice_files.csv", "independent_notices.csv", "class_b_confirmations.csv", "label_map.csv",
             "recheck_key.csv", "recheck_codex_form.csv", "recheck_scores.csv", "recheck_key_rest.csv",
             "recheck_codex_form_rest.csv", "recheck_scores_rest.csv", "recheck_adjudication.csv"):
    COPY[f"results/{name}"] = R / name
for d in ("library", "comparison", "sensitivity", "extra"):
    for f in (R / d).rglob("*"):
        if f.is_file():
            COPY[f"results/{d}/{f.relative_to(R / d).as_posix()}"] = f
for f in (ROOT / "scripts").glob("*.py"):
    COPY[f"scripts/{f.name}"] = f
for f in (ROOT / "paper" / "figures").glob("*.pdf"):
    COPY[f"paper/figures/{f.name}"] = f

for dst, src in COPY.items():
    if not src.exists():
        raise SystemExit(f"missing {src}")
    (OUT / dst).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, OUT / dst)

ap = (R / "APPROVED").read_text(encoding="utf8").splitlines()
hashes = [l for l in ap if re.match(r"^[0-9a-f]{64}  ", l)]
amend = [re.sub(r"after Codex review \d", "after review", l) for l in ap if l.startswith("Amended")]
(OUT / "results" / "APPROVED").write_text("\n".join(hashes + ["Approved 2026-12-12 under protocol v1 (frozen before any comparison)."] + amend) + "\n", encoding="utf8")

# Public protocol: two administrative lines (reviewer selection, submission logistics) are redacted; nothing else changes.
proto = (ROOT / "protocol.md").read_text(encoding="utf8")
frozen = hashlib.sha256((ROOT / "protocol.md").read_bytes()).hexdigest()
proto = re.sub(r"Complete the independent re-entry check\. The owner will select.*", "Complete the independent re-entry check. [Administrative note on choosing the checker redacted.]", proto)
proto = re.sub(r"- Use the anonymous conflict wording.*", "- [Administrative note on conflict-of-interest wording for anonymous review redacted.]", proto)
assert "will select" not in proto and "anonymous conflict" not in proto
(OUT / "protocol.md").write_text(f"<!-- Public copy of protocol v1. Two administrative lines are redacted; the frozen original has SHA-256 {frozen}. -->\n" + proto, encoding="utf8")
# Amendment log, copied from the project README
main = (ROOT / "README.md").read_text(encoding="utf8")
log = main[main.index("## Amendments after the freeze"):]
log = log[:log.index("\n## ", 5)].replace("## Amendments after the freeze", "# Amendments to protocol v1 after the freeze")
log = re.sub(r" \(Codex's answers kept in `results/[^`]+`\)", "", log).replace(", owner's paid plan", "")
log = re.sub(r"after Codex review \d", "after review", log)
(OUT / "amendments.md").write_text(log.strip() + "\n", encoding="utf8")

nums = dict(re.findall(r"\\newcommand\{\\n(\w+)\}\{([^}]*)\}", (ROOT / "paper" / "numbers.tex").read_text()))
count = lambda p: sum(1 for _ in csv.DictReader(open(p, encoding="utf8")))
readme = (ROOT / "dataset" / "README.md").read_text(encoding="utf8")
readme = readme.replace("Draft for the Zenodo record. Numbers marked TODO are filled from `results/` after the owner approves the source table.\n\n", "")
readme = readme.replace(" (draft)", "")
readme = readme.replace("| `results/notice_dates.csv` | TODO |", f"| `results/notice_dates.csv` | {count(R / 'notice_dates.csv')} |")
readme = readme.replace("| `results/independent_notices.csv` | TODO |", f"| `results/independent_notices.csv` | {count(R / 'independent_notices.csv')} |")
readme = readme.replace("| `results/label_map.csv` | TODO |", f"| `results/label_map.csv` | {count(R / 'label_map.csv')} |")
readme = readme.replace("""- A second coder re-entered a seeded random 20% of records without seeing the first entry. The second coder was an AI
  system (OpenAI Codex), not a person; agreement before adjudication is in `recheck/`. TODO numbers.""",
f"""- The first entry of the notice dates was made by an AI model (Claude Code) under the author's direction. A second,
  blinded entry of all {nums['RecheckAllN']} dated records was made by another AI model (OpenAI Codex): a seeded 20% sample
  ({nums['RecheckN']} records; dates agreed in {nums['RecheckDates']}) and then the remaining {nums['RecheckRestN']} (dates agreed in
  {nums['RecheckRestDatesAgree']}). Disagreements and their resolution are in `results/recheck_adjudication.csv`. No human
  re-entry has been made; two models can share an error.""")
(OUT / "README.md").write_text(readme, encoding="utf8")
MIT = """MIT License

Copyright (c) 2026 Syed Ahmer Shah

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
(OUT / "LICENSE.md").write_text("# Licences\n\nTables and documentation: Creative Commons Attribution 4.0 International (CC BY 4.0), "
                                "https://creativecommons.org/licenses/by/4.0/\n\nCode in `scripts/` and `reproduce.py`: MIT License, below.\n\n"
                                "Government notices are not included; they remain under their publishers' terms.\n\n---\n\n" + MIT, encoding="utf8")
with open(OUT / "MANIFEST.sha256", "w", encoding="utf8", newline="\n") as m:
    for f in sorted(OUT.rglob("*")):
        if f.is_file() and f.name != "MANIFEST.sha256":
            m.write(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(OUT).as_posix()}\n")
z = ROOT / "dist" / "zenodo.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            zf.write(f, f.relative_to(OUT).as_posix())
shutil.copy2(z, ROOT / "dist" / "holiday-library-audit-pakistan-v1.0.zip")  # the file uploaded to Zenodo
print(len(list(OUT.rglob("*.*"))), "files;", z, z.stat().st_size // 1024, "KiB")
print("TODO left in README:", [l for l in readme.splitlines() if "TODO" in l])
