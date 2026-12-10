#!/usr/bin/env python3
"""Section text for the rules layer: King's Printer HTML -> a pinned extract.

The structural layer keeps no statute text. The rules layer quotes the Act,
and every quote must be found word for word in the official text, so this
tool keeps a small pinned extract of only the sections a rules block cites.

  python3 tools/source_text.py extract Acts/B09 1 6 138 141 ...   # write sources/Acts_B09.sections.json
  python3 tools/source_text.py show Acts/B09 141                    # print one section's paragraphs
  python3 tools/source_text.py check Acts/B09 [--live]             # extract still matches the HTML

The HTML is read from src-data/docs/ (fetched by tools/fetch.py, or by this
tool with --live). Text keeps the source's own characters (curly quotes,
non-breaking hyphens); only runs of whitespace, including non-breaking
spaces, are folded to one space. Furniture is dropped: table of contents,
side notes, amendment credits and headings.

The extract reproduces Alberta statute text under the King's Printer's
permission statement (https://kings-printer.alberta.ca/copyright.cfm) and
carries the credit line. It is not the official text.
"""
import hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as g          # BlockParser, is_credit: same reading as the structural layer
import fetch as f             # get(), BASE, SRC

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SOURCES = os.path.join(ROOT, "sources")
CREDIT = "© Alberta King's Printer"
BODY = ("Section", "Subsection", "Clause", "Subclause", "Paragraph", "andoror")
SEC_RE = re.compile(r"^(\d+(?:\.\d+)*)(?=[\s(])")


def html_path(chapter):
    return os.path.join(f.SRC, "docs", chapter.replace("/", "_") + ".html")


def load_html(chapter, live=False):
    path = html_path(chapter)
    if live or not os.path.exists(path):
        data = f.get("%s/documents/%s.html" % (f.BASE, chapter))
        if not live:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
        return data
    with open(path, "rb") as fh:
        return fh.read()


def norm(text):
    return " ".join(text.replace(" ", " ").split())


def sections_of(data):
    """{label: [{"cls": style, "text": paragraph}]} for the body of an Act.
    A section starts at a Section-style paragraph that begins with its
    number and runs to the next one. Schedules are not read."""
    p = g.BlockParser()
    p.feed(data.decode("cp1252", "replace"))
    p.close()
    out, cur = {}, None
    for b in p.blocks:
        cls = b["classes"][0] if b["classes"] else ""
        text = norm(b["text"].replace("«", "").replace("»", ""))
        if not text or cls not in BODY or b["intable"]:
            continue
        if g.is_credit(text):
            continue
        if cls == "Section":
            m = SEC_RE.match(text)
            if m:
                cur = m.group(1)
                if cur in out:      # numbering restarted (a schedule): stop
                    break
                out[cur] = []
        if cur is not None:
            out[cur].append({"cls": cls, "text": text})
    return out


def section_text(paras):
    return " ".join(x["text"] for x in paras)


def extract_path(chapter):
    return os.path.join(SOURCES, chapter.replace("/", "_") + ".sections.json")


def load_extract(chapter):
    with open(extract_path(chapter), encoding="utf-8") as fh:
        return json.load(fh)


def build_extract(chapter, labels, fetched):
    data = load_html(chapter)
    secs = sections_of(data)
    missing = [l for l in labels if l not in secs]
    if missing:
        sys.exit("no such section in %s: %s" % (chapter, ", ".join(missing)))
    return {
        "chapter": chapter,
        "url": "%s/documents/%s.html" % (f.BASE, chapter),
        "sha256": hashlib.sha256(data).hexdigest(),
        "fetched": fetched,
        "credit": CREDIT,
        "note": "Extract for quote checking only. Not the official text.",
        "sections": {l: secs[l] for l in labels},
    }


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cmd, chapter = argv[1], argv[2]
    if cmd == "show":
        secs = sections_of(load_html(chapter))
        for lab in argv[3:]:
            for x in secs[lab]:
                print("[%s] %s" % (x["cls"], x["text"]))
            print()
    elif cmd == "extract":
        labels = [a for a in argv[3:] if not a.startswith("--")]
        fetched = next((a.split("=", 1)[1] for a in argv if a.startswith("--fetched=")), "")
        if not fetched:
            sys.exit("give --fetched=YYYY-MM-DD (the day the HTML was fetched)")
        ex = build_extract(chapter, labels, fetched)
        os.makedirs(SOURCES, exist_ok=True)
        with open(extract_path(chapter), "w", encoding="utf-8") as fh:
            json.dump(ex, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("wrote %s: %d sections, sha256 %s" % (
            os.path.relpath(extract_path(chapter), ROOT), len(labels), ex["sha256"][:12]))
    elif cmd == "check":
        ex = load_extract(chapter)
        live = "--live" in argv
        data = load_html(chapter, live=live)
        sha = hashlib.sha256(data).hexdigest()
        secs = sections_of(data)
        drift = [l for l, paras in ex["sections"].items() if secs.get(l) != paras]
        where = "live page" if live else "src-data copy"
        if sha != ex["sha256"]:
            print("note: %s differs from the pinned page (sha256 %s)" % (where, sha[:12]))
        if drift:
            sys.exit("DRIFT against the %s in sections: %s" % (where, ", ".join(drift)))
        print("extract matches the %s: %d sections" % (where, len(ex["sections"])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
