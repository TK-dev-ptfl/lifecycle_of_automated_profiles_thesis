"""Prevedie latex/literatura.bib na website/data/literature.ts.

Spustenie z koreňa repozitára:  python website/scripts/bib2ts.py
Sekcie sa berú z komentárov "% ===  VEDECKÉ ... ===" a "% ===  NEAKADEMICKÉ ... ===".
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIB = ROOT / "latex" / "literatura.bib"
OUT = ROOT / "website" / "data" / "literature.ts"

ACCENTS = {"'": "\u0301", "`": "\u0300", '"': "\u0308", "^": "\u0302", "~": "\u0303",
           "v": "\u030c", "c": "\u0327", "u": "\u0306", "=": "\u0304", ".": "\u0307"}


def delatex(s: str) -> str:
    import unicodedata
    s = re.sub(r"\{?\\i\}?(?![a-zA-Z])", "ı", s)
    s = re.sub(r"\{\\([\'`\"^~=.])\s*\{?(\\?\w)\}?\}", lambda m: m.group(2).lstrip("\\") + ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([\'`\"^~=.])\s*\{?(\\?\w)\}?", lambda m: m.group(2).lstrip("\\") + ACCENTS[m.group(1)], s)
    s = re.sub(r"\{\\([vcu])\s*\{?(\w)\}?\}", lambda m: m.group(2) + ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([vcu])\{(\w)\}", lambda m: m.group(2) + ACCENTS[m.group(1)], s)
    s = s.replace("\\&", "&").replace("--", "–").replace("~", " ").replace("\\_", "_")
    s = re.sub(r"\\url\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(emph|textit|textbf)\{([^}]*)\}", r"\2", s)
    s = s.replace("{", "").replace("}", "")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", s)).strip()


def fields(body: str) -> dict:
    out, i = {}, 0
    while True:
        m = re.compile(r"\s*,?\s*(\w+)\s*=\s*").match(body, i)
        if not m:
            break
        key, i = m.group(1).lower(), m.end()
        if body[i] == "{":
            depth, j = 0, i
            while True:
                depth += {"{": 1, "}": -1}.get(body[j], 0)
                if depth == 0:
                    break
                j += 1
            out[key], i = body[i + 1:j], j + 1
        elif body[i] == '"':
            j = body.index('"', i + 1)
            out[key], i = body[i + 1:j], j + 1
        else:
            m2 = re.compile(r"[^,\n]+").match(body, i)
            out[key], i = m2.group(0).strip(), m2.end()
    return out


def authors(s: str) -> str:
    s = s.strip()
    if s.startswith("{") and s.endswith("}") and s.count("{") == 1:
        return delatex(s)  # korporátny autor, napr. {Reddit, Inc.}
    names = []
    for a in re.split(r"\s+and\s+", s):
        if a.strip() == "others":
            names.append("et al.")
            continue
        a = delatex(a)
        if "," in a:
            last, first = [x.strip() for x in a.split(",", 1)]
            a = f"{first} {last}"
        names.append(a)
    if names[-1] == "et al.":
        return ", ".join(names[:-1]) + " et al."
    if len(names) > 3:
        return f"{names[0]} et al."
    return ", ".join(names[:-1]) + (" a " if len(names) > 1 else "") + names[-1]


def entry(kind: str, key: str, f: dict) -> dict:
    venue = f.get("journal") or f.get("booktitle") or f.get("howpublished") or f.get("publisher") or ""
    details = []
    if f.get("volume"):
        details.append(f["volume"] + (f"({f['number']})" if f.get("number") else ""))
    if f.get("pages"):
        details.append(f"s. {f['pages']}")
    url = f"https://doi.org/{f['doi']}" if f.get("doi") else f.get("url", "")
    url = re.sub(r"\\url\{([^}]*)\}", r"\1", url)
    if not url:
        m = re.search(r"\\url\{([^}]*)\}", f.get("howpublished", "") + f.get("note", ""))
        url = m.group(1) if m else ""
    return {
        "key": key,
        "authors": authors(f["author"]) if f.get("author") else "",
        "year": delatex(f.get("year", "")),
        "title": delatex(f.get("title", "")),
        "venue": delatex(re.sub(r"\\url\{[^}]*\}", "", venue)).strip(" ,."),
        "details": delatex(", ".join(details)),
        "url": re.sub(r"\s+", "", url),
    }


def main() -> None:
    text = BIB.read_text(encoding="utf-8")
    sections = {"science": [], "other": []}
    current = "science"
    for m in re.finditer(r"^%.*?(VEDECK|NEAKADEMICK).*$|@(\w+)\s*\{\s*([^,\s]+)\s*,", text, re.M):
        if m.group(1):
            current = "science" if m.group(1) == "VEDECK" else "other"
            continue
        start, depth, j = m.end(), 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        sections[current].append(entry(m.group(2).lower(), m.group(3), fields(text[start:j - 1])))
    ts = ("// Vygenerované skriptom website/scripts/bib2ts.py z latex/literatura.bib. Neupravovať ručne.\n\n"
          "export type BibEntry = { key: string; authors: string; year: string; title: string; "
          "venue: string; details: string; url: string };\n\n"
          f"export const literature: {{ science: BibEntry[]; other: BibEntry[] }} = "
          f"{json.dumps(sections, ensure_ascii=False, indent=2)};\n")
    OUT.write_text(ts, encoding="utf-8")
    print(f"{len(sections['science'])} vedeckých, {len(sections['other'])} ostatných -> {OUT}")


if __name__ == "__main__":
    main()
