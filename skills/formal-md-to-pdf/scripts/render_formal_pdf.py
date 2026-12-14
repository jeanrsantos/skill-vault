#!/usr/bin/env python3
"""
Formal Monochrome (Black & White) Markdown-to-PDF renderer using headless Chrome/Edge.

Usage:
    python render_formal_pdf.py <input.md> [output.pdf]
    python render_formal_pdf.py --dir <directory_with_md_files>
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

CANDIDATE_BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

CSS = """
@page {
  size: A4;
  margin: 20mm 18mm 20mm 18mm;
}
body {
  font-family: "Calibri", "Segoe UI", Arial, Helvetica, sans-serif;
  font-size: 9.8pt;
  line-height: 1.48;
  color: #111111;
  margin: 0;
  padding: 0;
}
h1 {
  font-size: 15.5pt;
  color: #000000;
  border-bottom: 2px solid #000000;
  padding-bottom: 6px;
  margin-top: 0;
  margin-bottom: 12px;
  letter-spacing: -0.01em;
}
h2 {
  font-size: 11.8pt;
  color: #000000;
  border-bottom: 1px solid #888888;
  padding-bottom: 3px;
  margin-top: 18px;
  margin-bottom: 8px;
  page-break-after: avoid;
}
h3 {
  font-size: 10.4pt;
  color: #1a1a1a;
  margin-top: 12px;
  margin-bottom: 6px;
  page-break-after: avoid;
}
p {
  margin: 6px 0;
  text-align: justify;
}
hr {
  border: none;
  border-top: 1px solid #cccccc;
  margin: 12px 0;
}
a {
  color: #111111;
  text-decoration: underline;
  text-decoration-color: #777777;
}
code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.6pt;
  background-color: #f2f2f2;
  padding: 1px 4px;
  border: 1px solid #dddddd;
  border-radius: 2px;
  color: #000000;
}
pre {
  background-color: #f6f6f6;
  border: 1px solid #bbbbbb;
  border-left: 3px solid #222222;
  padding: 8px 10px;
  overflow-x: auto;
  page-break-inside: avoid;
}
pre code {
  background: none;
  border: none;
  padding: 0;
  font-size: 8.5pt;
}
blockquote {
  margin: 10px 0;
  padding: 9px 12px;
  background-color: #f5f5f5;
  border: 1px solid #d4d4d4;
  border-left: 3.5px solid #000000;
  color: #111111;
  page-break-inside: avoid;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 12px 0;
  font-size: 8.8pt;
  page-break-inside: auto;
}
tr {
  page-break-inside: avoid;
  page-break-after: auto;
}
thead {
  display: table-header-group;
}
th {
  background-color: #ebebeb;
  color: #000000;
  font-weight: 700;
  padding: 6px 8px;
  border: 1px solid #444444;
}
td {
  padding: 6px 8px;
  border: 1px solid #999999;
  vertical-align: top;
}
tbody tr:nth-child(even) {
  background-color: #fafafa;
}
ul, ol {
  margin: 6px 0 8px 0;
  padding-left: 20px;
}
li {
  margin: 3px 0;
}
li.task {
  list-style-type: none;
  margin-left: -16px;
}
.chk {
  font-size: 10.5pt;
  color: #000000;
  margin-right: 4px;
}
"""


def find_browser() -> str:
    for path in CANDIDATE_BROWSERS:
        if os.path.isfile(path):
            return path
    for cmd in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(cmd)
        if found:
            return found
    raise FileNotFoundError("No Chrome, Chromium, or Edge executable found for headless PDF rendering.")


def inline_md(text: str) -> str:
    text = html.escape(text)
    code_spans = []

    def repl_code(m):
        idx = len(code_spans)
        code_spans.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", repl_code, text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r'(?<!href=")(https?://[^\s<]+)', r'<a href="\1">\1</a>', text)
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    for i, c in enumerate(code_spans):
        text = text.replace(f"\x00CODE{i}\x00", c)
    return text


def md_to_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)

    while i < n:
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        if re.match(r"^---+$", stripped):
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f'<pre><code class="lang-{html.escape(lang)}">{html.escape(chr(10).join(code_lines))}</code></pre>')
            continue
        m_head = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_head:
            lvl = len(m_head.group(1))
            out.append(f"<h{lvl}>{inline_md(m_head.group(2))}</h{lvl}>")
            i += 1
            continue
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append("<blockquote>" + "<br>".join(inline_md(l) for l in bq_lines) + "</blockquote>")
            continue
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            align_cells = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = [
                "center" if (a.startswith(":") and a.endswith(":")) else ("right" if a.endswith(":") else "left")
                for a in align_cells
            ]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            tbl = ["<table><thead><tr>"]
            for idx, hc in enumerate(header_cells):
                al = aligns[idx] if idx < len(aligns) else "left"
                tbl.append(f'<th style="text-align:{al}">{inline_md(hc)}</th>')
            tbl.append("</tr></thead><tbody>")
            for r in rows:
                tbl.append("<tr>")
                for idx, rc in enumerate(r):
                    al = aligns[idx] if idx < len(aligns) else "left"
                    tbl.append(f'<td style="text-align:{al}">{inline_md(rc)}</td>')
                tbl.append("</tr>")
            tbl.append("</tbody></table>")
            out.append("".join(tbl))
            continue
        if re.match(r"^(\*|-|\d+\.)\s+", stripped):
            is_ordered = bool(re.match(r"^\d+\.\s+", stripped))
            tag = "ol" if is_ordered else "ul"
            list_html = [f"<{tag}>"]
            while i < n:
                cur = lines[i]
                cur_s = cur.strip()
                if not cur_s:
                    break
                if re.match(r"^(\s{2,})(\*|-)\s+(.*)$", cur):
                    sub_items = []
                    while i < n and re.match(r"^(\s{2,})(\*|-)\s+(.*)$", lines[i]):
                        sm = re.match(r"^(\s{2,})(\*|-)\s+(.*)$", lines[i])
                        sub_items.append(f"<li>{inline_md(sm.group(3))}</li>")
                        i += 1
                    if list_html and list_html[-1].endswith("</li>"):
                        list_html[-1] = list_html[-1][:-5] + "<ul>" + "".join(sub_items) + "</ul></li>"
                    continue
                m_item = re.match(r"^(?:\*|-|\d+\.)\s+(.*)$", cur_s)
                if not m_item:
                    break
                item_txt = m_item.group(1)
                if item_txt.startswith("[ ] "):
                    list_html.append(f'<li class="task"><span class="chk">&#9744;</span> {inline_md(item_txt[4:])}</li>')
                elif item_txt.startswith(("[x] ", "[X] ")):
                    list_html.append(f'<li class="task"><span class="chk">&#9745;</span> {inline_md(item_txt[4:])}</li>')
                else:
                    list_html.append(f"<li>{inline_md(item_txt)}</li>")
                i += 1
            list_html.append(f"</{tag}>")
            out.append("".join(list_html))
            continue
        p_lines = []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,4}\s|---+$|```|>|\||\* |\- |\d+\.\s)", lines[i].strip()):
            p_lines.append(lines[i].strip())
            i += 1
        out.append("<p>" + "<br>".join(inline_md(l) for l in p_lines) + "</p>")

    return "\n".join(out)


def render_file(browser: str, md_path: str, pdf_path: str, tmpdir: str) -> None:
    with open(md_path, "r", encoding="utf-8") as f:
        md_content = f.read()
    title = os.path.splitext(os.path.basename(md_path))[0]
    for line in md_content.splitlines():
        if line.strip().startswith("# "):
            title = line.strip()[2:].strip()
            break
    full_html = (
        f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head>"
        f"<body>{md_to_html(md_content)}</body></html>"
    )
    html_path = os.path.join(tmpdir, os.path.basename(md_path) + ".html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)
    file_url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={os.path.abspath(pdf_path)}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not os.path.isfile(pdf_path):
        raise RuntimeError(f"Failed rendering {pdf_path} (rc={res.returncode}): {res.stderr}")
    print(f"OK: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")


def main():
    parser = argparse.ArgumentParser(description="Render Markdown documents to formal B&W A4 PDFs")
    parser.add_argument("input_md", nargs="?", help="Input Markdown file path")
    parser.add_argument("output_pdf", nargs="?", help="Optional output PDF file path")
    parser.add_argument("--dir", dest="directory", help="Render all .md files inside this directory")
    args = parser.parse_args()

    browser = find_browser()
    pairs = []
    if args.directory:
        d = os.path.abspath(args.directory)
        for fn in sorted(os.listdir(d)):
            if fn.lower().endswith(".md"):
                src = os.path.join(d, fn)
                dst = os.path.join(d, os.path.splitext(fn)[0] + ".pdf")
                pairs.append((src, dst))
    elif args.input_md:
        src = os.path.abspath(args.input_md)
        dst = os.path.abspath(args.output_pdf) if args.output_pdf else os.path.splitext(src)[0] + ".pdf"
        pairs.append((src, dst))
    else:
        parser.print_help()
        sys.exit(1)

    with tempfile.TemporaryDirectory() as tmpdir:
        for src, dst in pairs:
            render_file(browser, src, dst, tmpdir)


if __name__ == "__main__":
    main()
