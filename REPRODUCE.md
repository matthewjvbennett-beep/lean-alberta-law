# Reproduce this repo from the official source

Everything generated in this repo comes from one official
source. No law text or structure was typed by hand, except the
conversion code itself and the golden corpus in `golden/`
(hand-written expectations used to test the generator, not
part of the generated data).

## Source

Alberta King's Printer, Laws Online catalogue,
https://kings-printer.alberta.ca/laws_online.cfm, the official
source of Alberta's consolidated statutes and regulations. The
catalogue is a storefront; the fetcher uses the same pages a
reader uses:

- `GET /570.cfm?search_by=ACTS&txSubLoc=ACTS` and the A to Z
  catalogue pages (`/570.cfm?search_by=alpha&letter={A..Z}`)
  enumerate every product in the catalogue
- `GET /570.cfm?frm_isbn={isbn}&search_by=link` is one
  product's page: its title, its "Chapter/Regulation:"
  designation, its status, and its document links. A product
  is in scope when its status is "Office Consolidation" or
  "Current" and it carries a chapter or regulation
  designation (MODEL.md rule A1). Two in-scope products'
  pages carry no document link; their document codes are
  recorded as overrides in `tools/fetch.py` (MODEL.md A1)
- the document itself is served at
  `/documents/{Acts|Regs}/{page}.html` (and the same path
  with `.pdf`), where `{page}` is the product's document code

Alberta publishes no XML corpus and no API for its
consolidated law, and no parallel French collection. Per the
program's locked source decision, the generator parses the
HTML directly into the shared internal record model (parse,
cache, emit); no custom XML intermediate is built.

This repo was built from the fetch taken on Dec 8 and 9,
2026. Each product page records the date its consolidation
is current to; those dates are carried in the fetch cache.
Instruments that print only the unproclaimed or
not-in-force sections of an amendment Act (document codes
ending _unpr) are excluded at generation and counted in
results/counts.json (MODEL.md T4).

Alberta King's Printer holds copyright in Alberta
legislation and permits any person to reproduce Alberta
statutes and regulations without permission and without
charge, provided due diligence is exercised for accuracy and
copyright is acknowledged in the form "© Alberta King's
Printer" plus the year of first publication. This repo is
not an official version, and it holds structural data
extracted from the consolidations, not a reproduction of
the official text. See [LICENSE](LICENSE).

## Steps

```sh
# 1. Fetch the catalogue and the documents into src-data/
#    (not committed). The catalogue server answers slowly;
#    the fetcher is resumable: it skips product pages and
#    documents already cached.
python3 tools/fetch.py catalogue   # enumerate + product pages
python3 tools/fetch.py docs        # every in-scope HTML document

# 2. Parse the documents and generate Lean and results
python3 tools/generate.py all

# 3. Check the generator against the hand-written golden corpus
python3 tools/check-golden.py

# 4. Build and check everything (library, then every shard)
sh tools/build-all.sh
```

`src-data/` is not committed. The generated files it produces
are: `AbLaw/Index.lean`, `Gen/*.lean`, and everything under
`results/`.

The modelling assumptions the generator follows are written
down in [MODEL.md](MODEL.md). Products the catalogue lists
but the document server does not serve, and duplicate
catalogue products for the same document, are named in the
generator's excluded list in `results/counts.json`.

## Rules layer

The rules layer does not need the full source cache. From a
fresh clone:

```sh
# 1. Check every quote against the pinned extract and regenerate
python3 tools/rules_bca-approvals.py
git diff --exit-code AbLaw/Rules/ results/bca-approvals-rules.json

# 2. Build the library, including the rules, examples and proofs
lake build AbLaw

# 3. No unproved steps: prints nothing, then lists each theorem's axioms
grep -rnE 'sorry|native_decide|^axiom ' AbLaw/
lake env lean tests/Axioms.lean

# 4. Planted errors are caught
python3 tests/seeded/run_seeded_bca_approvals.py

# 5. Optional: the pinned extract still matches the live page
python3 tools/source_text.py check Acts/B09 --live
```

The rule format is described in
[docs/rule-shape.md](docs/rule-shape.md); the blocks are listed
in [docs/rules-blocks.json](docs/rules-blocks.json).

## Toolchain

Lean 4.23.0, Lake 5.0.0, core Lean only. No Mathlib.
Python 3 standard library only, for the fetcher, the
generator, and the precision sampler.
