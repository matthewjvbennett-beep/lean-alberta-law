#!/usr/bin/env python3
"""Fetcher: Alberta King's Printer Laws Online catalogue -> src-data/.

Official source: https://kings-printer.alberta.ca/laws_online.cfm
The catalogue is a storefront. Its search pages list every product
by initial letter:

  GET /570.cfm?search_by=alpha&letter={A..Z}
      Lists products as (ISBN, title) links.

  GET /570.cfm?frm_isbn={isbn}&search_by=link
      One product page: title, "Chapter/Regulation:" designation,
      "Status:", the ministry, a "Current to" date, and document
      links of the form
      1266.cfm?page={page}.cfm&leg_type={Acts|Regs}&isbncln=...
      The first document link is the instrument itself (later ones
      on an Act's page are its regulations). The document itself is
      served at /documents/{Acts|Regs}/{page}.html (HTML) and
      /documents/{Acts|Regs}/{page}.pdf (PDF).

A product is in scope when its status is "Office Consolidation"
(the King's Printer's consolidated law products) and it carries a
chapter or regulation designation. Kits, manuals, subscriptions,
gazettes and other storefront products carry no such designation
or status and are excluded by that rule, recorded in the manifest.

Usage:
  python3 tools/fetch.py catalogue   # alpha pages + product pages
  python3 tools/fetch.py docs        # fetch every in-scope HTML doc
  python3 tools/fetch.py all
Fetched files live under src-data/ and are NOT committed.
"""
import json, os, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kings-printer.alberta.ca"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "src-data")

def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last

def text_of(html):
    t = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = t.replace("&nbsp;", " ").replace("&#8209;", "-")
    t = re.sub(r"&[a-z#0-9]+;", " ", t)
    return " ".join(t.split())

def enumerate_products():
    prods = {}
    # the catalogue's own list-all view (search_by ignored server-side,
    # returns the full product list in one page)
    html = get(f"{BASE}/570.cfm?search_by=ACTS&txSubLoc=ACTS").decode("cp1252", "replace")
    for isbn, title in re.findall(
            r'570\.cfm\?frm_isbn=([^&"]+)&search_by=link"[^>]*>(.*?)</a>', html, re.S | re.I):
        title = " ".join(re.sub(r"<[^>]+>", " ", title).split())
        prods.setdefault(isbn, title)
    print(f"list-all: {len(prods)} products", file=sys.stderr)
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        html = get(f"{BASE}/570.cfm?search_by=alpha&letter={letter}").decode("cp1252", "replace")
        for isbn, title in re.findall(
                r'570\.cfm\?frm_isbn=([^&"]+)&search_by=link"[^>]*>(.*?)</a>', html, re.S | re.I):
            title = " ".join(re.sub(r"<[^>]+>", " ", title).split())
            prods.setdefault(isbn, title)
        print(f"letter {letter}: {len(prods)} products so far", file=sys.stderr)
    return [{"isbn": k, "title": v} for k, v in sorted(prods.items())]

# Products whose catalogue page carries no document link at all,
# although the office consolidation itself is served at the
# usual /documents/ URL. Verified live on Dec 9, 2026: the
# document at the derived URL is the named instrument.
OVERRIDES = {
    "9780779862504": ("S16P3", "Acts"),      # Special Days Act, SA 2022 c S-16.3
    "9780779865888": ("2026_186", "Regs"),   # Traveller Protection and Destination Development Regulation, AR 186/2026
}

def product_info(p):
    cache = os.path.join(SRC, "products", p["isbn"] + ".html")
    if os.path.exists(cache) and os.path.getsize(cache) > 3000:
        data = open(cache, "rb").read()
    else:
        url = f"{BASE}/570.cfm?frm_isbn={p['isbn']}&search_by=link"
        data = get(url)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        open(cache, "wb").write(data)
    html = data.decode("cp1252", "replace")
    t = text_of(html)
    m = re.search(r"Chapter/Regulation:\s*(.+?)\s*Status:\s*(.+?)\s*(?:Ministry Responsible:|$)", t)
    chapter = m.group(1).strip() if m else ""
    status = m.group(2).strip() if m else ""
    # The status line is followed on the page by the related-acts
    # list and storefront text; the status itself ends there.
    status = re.split(r"\s+(?:Related Act|Current to|Item/ISBN#|"
                      r"Pages\b|View PDF|New Product)", status)[0].strip()
    cur = re.search(r"Current to\s*([0-9/]+)", t)
    docs = re.findall(r"1266\.cfm\?page=([^&]+)\.cfm&leg_type=(Acts|Regs)", html)
    page, leg = (docs[0] if docs else ("", ""))
    if not page and p["isbn"] in OVERRIDES:
        page, leg = OVERRIDES[p["isbn"]]
    return {**p, "chapter": chapter, "status": status,
            "currentTo": cur.group(1) if cur else "",
            "page": page, "legType": leg,
            "relatedDocs": [{"page": a, "legType": b} for a, b in docs[1:]]}

def catalogue():
    os.makedirs(SRC, exist_ok=True)
    prods = enumerate_products()
    print(f"{len(prods)} products; fetching product pages", file=sys.stderr)
    out, fails = [], []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(product_info, p): p for p in prods}
        for i, f in enumerate(futs):
            try:
                out.append(f.result())
            except Exception as e:
                fails.append({**futs[f], "error": str(e)})
            if i % 500 == 0:
                print(f"  {i}/{len(prods)}", file=sys.stderr)
    out.sort(key=lambda r: (r["legType"], r["page"], r["title"]))
    json.dump({"products": out, "failures": fails},
              open(os.path.join(SRC, "catalogue.json"), "w"), indent=1)
    ins = [r for r in out if r["status"] in ("Office Consolidation", "Current") and r["page"]]
    print(f"catalogue: {len(out)} products, {len(ins)} in-scope consolidations, "
          f"{len(fails)} product-page failures", file=sys.stderr)
    return out

def docs():
    cat = json.load(open(os.path.join(SRC, "catalogue.json")))
    ins = [r for r in cat["products"]
           if r["status"] in ("Office Consolidation", "Current") and r["page"]]
    # duplicate (legType,page) rows: keep the first (newest listing wins
    # is NOT assumed; duplicates are recorded in the manifest)
    seen, todo, dups = {}, [], []
    for r in ins:
        key = (r["legType"], r["page"])
        if key in seen:
            dups.append(r)
        else:
            seen[key] = r
            todo.append(r)
    os.makedirs(os.path.join(SRC, "docs"), exist_ok=True)
    def fetch_one(r):
        path = os.path.join(SRC, "docs", f"{r['legType']}_{r['page']}.html")
        if os.path.exists(path) and os.path.getsize(path) > 2000:
            return ("cached", r, "")
        try:
            data = get(f"{BASE}/documents/{r['legType']}/{r['page']}.html")
        except Exception as e:
            return ("error", r, str(e))
        if len(data) < 500 or b"404" in data[:2000] and b"<title>404" in data[:2000]:
            return ("bad", r, "short or 404 page")
        open(path, "wb").write(data)
        return ("ok", r, "")
    counts, errors = {}, []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for st, r, msg in ex.map(fetch_one, todo):
            counts[st] = counts.get(st, 0) + 1
            if st in ("error", "bad"):
                errors.append({"chapter": r["chapter"], "title": r["title"],
                               "page": r["page"], "legType": r["legType"],
                               "error": msg})
    json.dump({"fetched": counts, "duplicates": dups, "errors": errors,
               "inScope": len(ins), "uniqueDocs": len(todo)},
              open(os.path.join(SRC, "manifest.json"), "w"), indent=1)
    print(f"docs: {counts}, duplicates {len(dups)}, errors {len(errors)}",
          file=sys.stderr)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("catalogue", "all"):
        catalogue()
    if cmd in ("docs", "all"):
        docs()
