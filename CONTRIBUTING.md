# Contributing

Corrections are welcome here. A correction means someone
checked the work against the official text, and the data
gets better. If you find something wrong, the fastest route
is a defect report (below). Generator fixes, recounts, and
audit findings are welcome too.

The one rule: change the generator (`tools/`) or the
hand-written core (`AbLaw/`). Never edit generated files
(`Gen/`, `AbLaw/Index.lean`, everything under `results/`).
The maintainers regenerate those from the official source,
and a hand edit to them is lost at the next regeneration.

## Report a defect

Open a Defect report issue; the issue template carries the
fields. A useful report names:

- the instrument (title, and its chapter or regulation
  designation, such as SA 2022 c S-16.3 or AR 186/2026)
- the section or subdivision
- what this repo's data or fault list says
- what the official text says, with a link to the document
  at https://kings-printer.alberta.ca

A confirmed defect is fixed in the generator, never patched
in the generated data. The fix lands with a regeneration,
so the fault lists and counts move only when the generator
changes.

## Fix the generator

A generator fix is a change to `tools/generate.py` (or to
the fetcher, `tools/fetch.py`). A fix has to carry:

- The golden corpus still passes: `python3
  tools/check-golden.py` reports every case matching
  exactly (its full output also lands in
  `results/golden-check.txt`). The golden files in
  `golden/` were written by hand from the raw official
  source, by agents other than the generator's author, and
  the generator has to reproduce them.
- A new golden case, when the fix closes a misread class (a
  kind of block or citation the generator read wrong). A
  fix without a case can regress silently at the next
  change.
- An update to the assumptions register in
  [MODEL.md](MODEL.md), in the same pull request, when the
  fix changes a modelling rule. The register is the record
  of what the generator assumes; a rule that changes in
  code and not in the register leaves the record wrong.

One limit, stated plainly: the golden check and a full
regeneration both run against the fetched source cache in
`src-data/`, which is not in this repo. A full fetch walks
the whole catalogue and pulls 1,380 documents (see
REPRODUCE.md). An outside contributor can fetch the
documents a fix touches and check those, but cannot fully
verify a generated change alone. Maintainers regenerate
locally from the full cache and diff before merging. If the
generated files in a pull request do not match a fresh
regeneration, the generated files are dropped and the
generator change is what gets reviewed.

## Contribute verification

Verification is a contribution on its own; it does not need
a code change. Three forms land here:

- An independent recount: rebuild the counts or a fault
  list from the published files, or from your own fetch,
  by a route that does not reuse the generator's code, and
  report where your numbers differ.
- A model-audit finding: pick a class of blocks or
  citations that looks anomalous (a cluster in a fault
  list, a heading form the register does not name), sample
  it against the official text, and file the finding with
  the sample and the disposition you propose. The
  Model-audit finding issue template carries the fields,
  and MODEL-AUDIT.md, with its dispositions in
  MODEL-AUDIT-DISPOSITIONS.md, shows the form findings
  took in this build.
- An outside judge verdict: run a judge over the build
  record (CHARTER.md, MODEL.md, VERIFICATION.md,
  results/counts.json) and file the verdict with the
  evidence it rests on. A judge from a different model
  family than the builders is the most valuable run. The
  worked example is the Neon judge addendum in
  [VERIFICATION.md](VERIFICATION.md) (Dec 9, 2026): the
  judge concurred with notes, and the notes were fixed in
  the documents.

Each lands as a pull request or an issue with its evidence
attached. Verdicts and fixes travel in separate pull
requests.

## The verification bar

- The golden corpus passes: `python3 tools/check-golden.py`,
  every case exact.
- No `sorry` and no `native_decide` anywhere in `AbLaw/` or
  `Gen/`. Shard theorems are proved by plain `decide`.
- Anything that claims a full build carries build-log
  evidence: `results/build-log.txt`, one PASS line per
  shard, produced by `tools/build-all.sh`.
- Numbers come only from generated files. A count typed by
  hand into a document or a pull request is not evidence.

## Licence

Contributions are accepted under the terms in
[LICENSE](LICENSE): MIT for the code. The law data is
Alberta enactments, held under the Alberta King's Printer
terms noted in the README and in LICENSE.
