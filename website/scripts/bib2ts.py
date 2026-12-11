"""Prevedie website/public/bib/literatura.bib na website/data/literature.ts.

Spustenie z koreňa repozitára:  python website/scripts/bib2ts.py
Skupiny sa berú z komentárov "% ===  A. ... ===", "% ===  B. ... ===", "% ===  C. ... ===".
Číslo [n] zodpovedá poradiu v zozname literatúry v PDF práce (štýl unsrt = poradie citovania).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIB = ROOT / "website" / "public" / "bib" / "literatura.bib"
OUT = ROOT / "website" / "data" / "literature.ts"

# Poradie citovania v práci (zoznam literatúry v PDF). Kľúče mimo zoznamu v práci zatiaľ nie sú citované.
THESIS_ORDER = [
    "varol2017humanbots", "rossetti2023bots", "feng2024llmbots", "nwala2023bloc", "hao2024undbot",
    "reddit2023sec", "radivojevic2024llms", "jarad2026tls", "venugopalan2024fpinconsistent",
    "le2022socialbots", "gdpr_botdetection", "antal2021sapimouse", "breiman2001rf", "iliou2021webbots",
    "acien2022becaptcha", "google_recaptcha_v3", "creepjs", "fingerprintjs_botd", "killourhy2009keystroke",
    "dhakal2018typing", "playwright", "pedregosa2011sklearn", "rebrowser_botdetector", "ip_api",
    "laperdrix2020survey", "hays2023simplistic", "hanley1982auc", "fitts1954information",
    "flash1985coordination", "plamondon1995kinematic", "phillips2000mouse",
]
# Odkaz na originál pre záznamy, ktoré v .bib nemajú DOI ani URL
URL_OVERRIDE = {"pedregosa2011sklearn": "https://jmlr.org/papers/v12/pedregosa11a.html"}
GROUPS = {
    "A": "Prieskum literatúry a súčasný stav problematiky",
    "B": "Práce použité na citáciu údajov a tvrdení",
    "C": "Knižnice a nástroje",
}

ACCENTS = {"'": "\u0301", "`": "\u0300", '"': "\u0308", "^": "\u0302", "~": "\u0303",
           "v": "\u030c", "c": "\u0327", "u": "\u0306", "=": "\u0304", ".": "\u0307"}
URL_CMD = re.compile(r"\\url\{([^}]*)\}")


def delatex(s: str) -> str:
    import unicodedata
    s = re.sub(r"\{?\\i\}?(?![a-zA-Z])", "ı", s)
    s = re.sub(r"\{\\([\'`\"^~=.])\s*\{?(\\?\w)\}?\}", lambda m: m.group(2).lstrip("\\") + ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([\'`\"^~=.])\s*\{?(\\?\w)\}?", lambda m: m.group(2).lstrip("\\") + ACCENTS[m.group(1)], s)
    s = re.sub(r"\{\\([vcu])\s*\{?(\w)\}?\}", lambda m: m.group(2) + ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([vcu])\{(\w)\}", lambda m: m.group(2) + ACCENTS[m.group(1)], s)
    s = s.replace("\\&", "&").replace("--", "–").replace("~", " ").replace("\\_", "_")
    s = URL_CMD.sub(r"\1", s)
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


def link(key: str, f: dict) -> str:
    if f.get("doi"):
        return f"https://doi.org/{f['doi']}"
    if f.get("url"):
        return URL_CMD.sub(r"\1", f["url"])
    m = URL_CMD.search(f.get("howpublished", "") + f.get("note", ""))
    if m:
        return m.group(1)
    m = re.search(r"arXiv:(\d{4}\.\d{4,5})", f.get("journal", "") + f.get("eprint", ""))
    if m:
        return f"https://arxiv.org/abs/{m.group(1)}"
    return URL_OVERRIDE.get(key, "")


def entry(key: str, f: dict) -> dict:
    venue = f.get("journal") or f.get("booktitle") or f.get("howpublished") or f.get("publisher") or ""
    details = []
    if f.get("volume"):
        details.append(f["volume"] + (f"({f['number']})" if f.get("number") else ""))
    if f.get("pages"):
        details.append(f"s. {f['pages']}")
    return {
        "key": key,
        "n": THESIS_ORDER.index(key) + 1 if key in THESIS_ORDER else None,
        "authors": authors(f["author"]) if f.get("author") else "",
        "year": delatex(f.get("year", "")),
        "title": delatex(f.get("title", "")),
        "venue": delatex(URL_CMD.sub("", venue)).strip(" ,."),
        "note": delatex(f.get("note", "")),
        "details": delatex(", ".join(details)),
        "url": re.sub(r"\s+", "", link(key, f)),
    }


def main() -> None:
    text = BIB.read_text(encoding="utf-8")
    groups = {g: [] for g in GROUPS}
    current = "A"
    for m in re.finditer(r"^%\s*=+\s*([ABC])\.\s.*$|@(\w+)\s*\{\s*([^,\s]+)\s*,", text, re.M):
        if m.group(1):
            current = m.group(1)
            continue
        start, depth, j = m.end(), 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        groups[current].append(entry(m.group(3), fields(text[start:j - 1])))
    for items in groups.values():
        items.sort(key=lambda e: e["n"] or 999)
    data = [{"id": g, "title": GROUPS[g], "items": groups[g]} for g in GROUPS]
    keys = {e["key"] for g in data for e in g["items"]}
    missing = [k for k in THESIS_ORDER if k not in keys]
    if missing:
        raise SystemExit(f"V .bib chýbajú citované kľúče: {missing}")
    ts = ("// Vygenerované skriptom website/scripts/bib2ts.py z website/public/bib/literatura.bib. "
          "Neupravovať ručne.\n\n"
          "export type BibEntry = { key: string; n: number | null; authors: string; year: string; "
          "title: string; venue: string; note: string; details: string; url: string };\n"
          "export type BibGroup = { id: string; title: string; items: BibEntry[] };\n\n"
          f"export const literature: BibGroup[] = {json.dumps(data, ensure_ascii=False, indent=2)};\n")
    OUT.write_text(ts, encoding="utf-8", newline="\n")
    for g in data:
        print(g["id"], len(g["items"]), "bez odkazu:", [e["key"] for e in g["items"] if not e["url"]])
    print("->", OUT)


if __name__ == "__main__":
    main()
