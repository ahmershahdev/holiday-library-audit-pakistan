"""Write paper/preview.html: a readable preview of paper/main.tex with numbers filled in (not the submission file)."""
import html, pathlib, re
import pymupdf as fitz

P = pathlib.Path(__file__).resolve().parent.parent / "paper"
nums = dict(re.findall(r"\\newcommand\{\\(n\w+)\}\{([^}]*)\}", (P / "numbers.tex").read_text()))
t = (P / "main.tex").read_text(encoding="utf8")
t = t[t.index("\\begin{document}"):t.index("\\end{document}")]
t = re.sub(r"(?m)^%.*\n", "", t)
t = re.sub(r"\\(n[A-Z]\w*)(\{\})?", lambda m: nums.get(m.group(1), m.group(0)), t)
bib = re.findall(r"\\bibitem\{(\w+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})", t, re.S)
keys = {k: i + 1 for i, (k, _) in enumerate(bib)}
t = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", "@@BIB@@", t, flags=re.S)
for f in (P / "figures").glob("*.pdf"):
    fitz.open(f)[0].get_pixmap(dpi=110).save(P / "figures" / (f.stem + ".png"))
def fig(m):
    src = re.search(r"\\includegraphics\[[^\]]*\]\{figures/(\w+)\.pdf\}", m.group(0)).group(1)
    cap = re.search(r"\\caption\{(.*?)\}\s*\\label", m.group(0), re.S).group(1)
    return f'<figure><img src="figures/{src}.png" style="max-width:100%"><figcaption>{cap}</figcaption></figure>'
t = re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", fig, t, flags=re.S)
def tab(m):
    cap = re.search(r"\\caption\{(.*?)\}\s*\\label", m.group(0), re.S).group(1)
    body = re.search(r"\\toprule(.*?)\\bottomrule", m.group(0), re.S).group(1)
    rows = [r for r in re.split(r"\\\\", re.sub(r"\\midrule|\\multicolumn\{(\d)\}\{c\}\{([^}]*)\}", lambda x: x.group(2) or "", body)) if r.strip()]
    trs = "".join("<tr>" + "".join(f"<td>{c.strip()}</td>" for c in r.split("&")) + "</tr>" for r in rows)
    return f"<p><b>Table.</b> {cap}</p><table border=1 cellpadding=4 style='border-collapse:collapse'>{trs}</table>"
t = re.sub(r"\\begin\{table\}.*?\\end\{table\}", tab, t, flags=re.S)
rep = [(r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>'), (r"\\url\{([^}]*)\}", r'<a href="\1">\1</a>'), (r"\\maketitle", ""), (r"\\begin\{abstract\}", "<h2>Abstract</h2>"), (r"\\end\{abstract\}", ""),
       (r"\\section\*?\{([^}]*)\}", r"<h2>\1</h2>"), (r"\\subsection\{([^}]*)\}", r"<h3>\1</h3>"),
       (r"\\paragraph\{([^}]*)\}", r"<b>\1</b> "), (r"\\emph\{([^}]*)\}", r"<i>\1</i>"),
       (r"\\texttt\{([^}]*)\}", r"<code>\1</code>"), (r"\\todo\{([^}]*)\}", r'<span style="color:red">[TODO: \1]</span>'),
       (r"\\label\{[^}]*\}", ""), (r"Section~\\ref\{[^}]*\}", "the Threats section"),
       (r"(Figure|Table)~\\ref\{[^}]*\}", r"\1 below"), (r"\\begin\{description\}|\\end\{description\}", ""),
       (r"\\item\[([^\]]*)\]", r"<br><b>\1</b> "), (r"\\%", "%"), (r"--", "–"), (r"~", " "), (r"\\ldots", "…"),
       (r"\\#", "#"), (r'\\"a', "ä"), (r'\\"u', "ü"), (r"\\ ", " "), (r"\\'a", "á"), (r"\\\\", "<br>"), (r"\\\.", "."), (r"\\_", "_")]
for a, b in rep:
    t = re.sub(a, b, t)
t = re.sub(r"\\cite\{([^}]*)\}", lambda m: "[" + ", ".join(str(keys[k.strip()]) for k in m.group(1).split(",")) + "]", t)
t = t.replace("\\begin{document}", "")
t = "".join(f"<p>{p}</p>" if not p.strip().startswith("<h") else p for p in t.split("\n\n"))
def _clean(b):
    b = re.sub(r"\\doi\{([^}]*)\}", r'doi:<a href="https://doi.org/\1">\1</a>', b)
    b = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>', b)
    b = re.sub(r"\\emph\{([^}]*)\}", r"<i>\1</i>", b)
    b = b.replace('\\"a', "ä").replace('\\"u', "ü").replace("\\ ", " ").replace("~", " ").replace("\\'a", "á").replace("\\_", "_").replace("--", "–")
    return b.strip()
refs = "".join(f"<li>{_clean(b)}</li>" for _, b in bib)
t = t.replace("@@BIB@@", f"<h2>References</h2><ol>{refs}</ol>")
head = ("<html><head><meta charset='utf-8'><title>Paper 001 preview</title><style>body{max-width:820px;margin:auto;"
        "font-family:Georgia,serif;line-height:1.5;padding:20px}</style></head><body>"
        "<p style='background:#ffe;padding:8px'>Preview only, generated from main.tex. Draft: not ready to submit.</p>"
        "<h1>How Accurate Is an Open-Source Holiday Library for Pakistan?</h1><p>Syed Ahmer Shah</p>")
(P / "preview.html").write_text(head + t + "</body></html>", encoding="utf8")
print("wrote", P / "preview.html")
