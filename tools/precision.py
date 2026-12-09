#!/usr/bin/env python3
"""Precision measurement for the reference extractor.

The King's Printer HTML tags no cross-references, so
tools/generate.py extracts them from untagged text by pattern.
Following the federal build's F1 method and the Ontario build,
the extractor's precision is measured on a stratified random
sample of found citations, read in context and judged one by
one:

  python3 tools/precision.py sample    # write results/precision-sample.csv
  # judge each row: fill results/precision-verdicts.json with
  # {"<row>": true/false, ...} (true = the citation is a real
  # cross-reference of the recorded kind, to the recorded target)
  python3 tools/precision.py score     # write results/precision.json

Strata: kind (internal, external, definition), 40 rows each,
120 total, drawn from the main reference classes only (table
references are a separate class and are not sampled). The seed
is fixed, so the sample is reproducible. Recall is not measured
and is not claimed (MODEL.md).

The sampling pass re-runs the generator's own parse and
extraction (tools/generate.py, imported) over the cached
documents, so the sample is drawn from exactly what the
generator records. The context window shown for each row is
found by locating the citation mention in the citing unit's
text; it is display only and does not affect the sample.
"""
import csv
import importlib.util
import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "generate", os.path.join(ROOT, "tools", "generate.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

SEED = 20261209
PER_STRATUM = 40


def all_citations():
    """Every main-class citation the generator extracts, with the
    citing unit's text kept for the context window."""
    cat = json.load(open(os.path.join(ROOT, "src-data", "catalogue.json")))
    ins = [r for r in cat["products"]
           if r["status"] in ("Office Consolidation", "Current") and r["page"]]
    seen, records = {}, []
    for r in ins:
        key = (r["legType"], r["page"])
        if key not in seen:
            seen[key] = r
            records.append(r)
    # mirror tools/generate.py collect(): _unpr instruments
    # are amendment material, excluded (MODEL.md T4)
    records = [r for r in records if not r["page"].endswith("_unpr")]
    name_index = {"exact": {}, "tokens": {}}
    tok_collide = set()
    for r in records:
        code = f"{r['legType']}/{r['page']}"
        for kind, key in gen.name_variants(r["title"]):
            if kind == "exact":
                name_index["exact"].setdefault(key, code)
            else:
                if key in name_index["tokens"] and name_index["tokens"][key] != code:
                    tok_collide.add(key)
                name_index["tokens"].setdefault(key, code)
        if r["legType"] == "Regs":
            m = re.match(r"^(\d+)/(\d{4})$", r["chapter"].strip())
            if m:
                short = f"{m.group(1)}/{m.group(2)[-2:]}"
                for alias in (f"alberta regulation {short}", f"ar {short}"):
                    name_index["exact"].setdefault(alias, code)
    for k in tok_collide:
        del name_index["tokens"][k]
    cites = []
    for r in records:
        path = os.path.join(ROOT, "src-data", "docs",
                            f"{r['legType']}_{r['page']}.html")
        if not os.path.exists(path):
            continue
        raw = open(path, "rb").read().decode("cp1252", "replace")
        bp = gen.BlockParser()
        bp.feed(raw)
        parsed = gen.parse_doc(bp.blocks)
        is_reg = r["legType"] == "Regs"
        enabling_target = None
        if is_reg and parsed["enabling"]:
            enabling_target = gen.resolve_name(name_index, parsed["enabling"]) \
                or parsed["enabling"]
        ctx_labels = {}
        for s in parsed["sections"]:
            ctx_labels.setdefault(s["ctx"], []).append(s["label"])
        units = [(parsed["frontmatter"], "frontmatter")]
        for s in parsed["sections"]:
            units.append((s["text"], f"{s['ctx']}:{s['label']}"))
        chapter = f"{r['legType']}/{r['page']}"
        fed = "Income Tax Act (Canada)" \
            if (r["legType"], r["page"]) in (("Acts", "a15"),
                                             ("Acts", "a30")) else None
        for txt, site in units:
            if not txt:
                continue
            i2, e2, d2 = gen.extract_refs(txt, site, is_reg, enabling_target,
                                          name_index, parsed["schedmap"],
                                          ctx_labels, set(parsed["defs"]),
                                          federal_target=fed)
            for tgt in i2:
                cites.append({"chapter": chapter, "site": site, "kind": "internal",
                              "target": tgt[1], "text": txt})
            for tgt in e2:
                cites.append({"chapter": chapter, "site": site, "kind": "external",
                              "target": tgt[1], "text": txt})
            for tgt in d2:
                cites.append({"chapter": chapter, "site": site, "kind": "defref",
                              "target": tgt[1], "text": txt})
    return cites


def context_for(c):
    txt = c["text"]
    tgt = c["target"]
    m = None
    if c["kind"] == "internal":
        lab = tgt.split(":")[-1]
        m = re.search(r"(?:[Ss]ections?|[Ss]ubsections?|[Cc]lauses?|"
                      r"[Ss]ubparagraphs?)\s+" + re.escape(lab) + r"\b", txt)
    elif c["kind"] == "defref":
        m = re.search(r"[Dd]efinitions?\s+of\s+[“\"]" + re.escape(tgt) + r"[”\"]", txt)
    if m is None:
        i = txt.find(tgt)
        if i >= 0:
            return txt[max(0, i - 110):i + len(tgt) + 110]
        return txt[:220]
    return txt[max(0, m.start() - 110):m.end() + 110]


def sample():
    cites = all_citations()
    rng = random.Random(SEED)
    rows = []
    for kind in ("internal", "external", "defref"):
        pool = [c for c in cites if c["kind"] == kind]
        rng.shuffle(pool)
        rows += pool[:PER_STRATUM]
        print(f"{kind}: pool {len(pool)}, sampled {min(PER_STRATUM, len(pool))}",
              file=sys.stderr)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "precision-sample.csv"), "w",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "chapter", "site", "kind", "target", "context"])
        for i, c in enumerate(rows):
            w.writerow([i, c["chapter"], c["site"], c["kind"], c["target"],
                        context_for(c)])
    print(f"{len(rows)} sample rows written")


def score():
    with open(os.path.join(ROOT, "results", "precision-sample.csv"),
              newline="") as f:
        rows = list(csv.DictReader(f))
    with open(os.path.join(ROOT, "results", "precision-verdicts.json")) as f:
        verdicts = json.load(f)
    per, tot, good = {}, 0, 0
    for r in rows:
        v = verdicts.get(r["row"])
        if v is None:
            print(f"row {r['row']} unjudged", file=sys.stderr)
            continue
        a, b = per.get(r["kind"], (0, 0))
        per[r["kind"]] = (a + (1 if v else 0), b + 1)
        tot += 1
        good += 1 if v else 0
    out = {"seed": SEED, "judged": tot, "truePositives": good,
           "precision": round(good / tot, 4) if tot else None,
           "byKind": {k: {"true": a, "n": b,
                          "precision": round(a / b, 4) if b else None}
                      for k, (a, b) in sorted(per.items())},
           "note": "Precision of the pattern extraction on a stratified "
                   "random sample of found citations, each read in context "
                   "and judged by hand. Recall is not measured."}
    with open(os.path.join(ROOT, "results", "precision.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]]()
