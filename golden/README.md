# Golden corpus: Lean Alberta Law

Instruments whose expected structure and references are written
by hand from the raw official source, by an agent who is not the
generator's author, covering every block type the Alberta source
has (MODEL.md). The generator must reproduce each case exactly;
the check (`tools/check-golden.py`, to be written with the
generator's test tooling) runs on every generator change.

## Cases

- `acts-A14.json`: Alberta Bill of Rights, RSA 2000 c A-14.
  Hand-written Dec 9, 2026 from
  https://kings-printer.alberta.ca/documents/Acts/A14.html
  (Title, Chapter, Preamble, Enacting, Sidenote, Section,
  Subsection, Clause, Subclause, Citation blocks; clause-form
  definitions; a multi-label repealed-subsection block; an
  empty trailing block). Two generator fixes are queued from
  this case, to land before the first generation run: split
  multi-label subdivision blocks, and skip empty-text blocks.

## Corrections

- Dec 9, 2026 (resume run): `acts-A14.json` stated
  `subdivisionCount: 34`, but its own hand-written per-section
  subdivision lists sum to 35 (4 + 15 + 3 + 2 + 5 + 6 over
  ss. 0.1, 1, 3, 3.1, 4, 5), and a recount against the raw
  document confirms 35. The count field was corrected to 35;
  the per-section lists were not changed. The generator, with
  the fixes below, reproduces the case exactly.
- The two queued generator fixes landed before the first
  generation run, plus a third found by testing this case:
  split multi-label subdivision blocks; skip empty-text
  blocks; and the section label pattern now accepts the
  glued form "1(1)" (a label followed directly by the first
  subsection parenthesis, with no space), which ss. 1, 3,
  3.1, 4 and 5 of this Act all use (MODEL.md B1).

## Cases, completed Dec 9, 2026

- `acts-A14.json`: Alberta Bill of Rights (above).
- `regs-1996_272.json`: ABC Benefits Corporation Regulation,
  AR 272/96. A regulation with an Actname block (enabling Act
  attribution), own-text definitions, formula continuations,
  and decimal and uppercase labels. Hand-written from the raw
  HTML with an official-PDF spot-check.
- `acts-i03.json`: Insurance Act, RSA 2000 c I-3. The large
  Act case: 902 sections, ranged section blocks, pointer
  definitions, editorial NOTE blocks, split italic name spans.
  Hand-written with an independent parser and an official-PDF
  spot-check.
- `acts-L21P5.json`: Local Government Fiscal Framework Act,
  SA 2019 c L-21.5. The numbering-restart case: body sections
  1 to 12 and Schedule sections 1 to 9 as distinct (context,
  label) sections, with "of the Schedule" citations targeting
  the schedule context. Hand-written from the raw HTML with
  an official-PDF spot-check.

All four cases pass `tools/check-golden.py` (Dec 9, 2026).

## Corrections and amendments, Dec 9, 2026

- `regs-1996_272.json` and `acts-i03.json` were amended under
  the clarified MODEL.md rules (B2 continuation rule, R2
  occurrence counting, R7 defined-term convention) and, for
  two i03 external targets, the completed catalogue. Full
  records: `amendments-272-2026-12-09.md` and
  `amendments-i03-2026-12-09.md`.
- The generator fixes the corpus forced, all recorded in
  MODEL.md: glued and ranged section labels (B1, I2);
  multi-label subdivision blocks (B2); decimal subsection
  labels and uppercase and decimal subdivision labels (B2);
  unlabelled subdivision blocks record "cont:" (B2);
  editorial NOTE blocks are furniture (B4, T6); the citation
  scanner (one pair per designation per mention, pins
  dropped, continuation pin groups merged, ranges expanded
  over the instrument's own section sequence, split italic
  name spans joined, "former" names never resolved,
  anaphoric antecedents, "of the Schedule" with one
  schedule) (R2, R3, R9); the widened definition harvest
  (R7); the "TERM, as defined in section ..." definition
  reference (R7).

## Known gaps in the corpus

- No case has a reprint schedule (T2) or an
  amendments-not-in-force block (T4) as a hand-checked
  instrument; no Alberta instrument at hand-writable size
  with those features was found. The block classes are
  handled by the T-rules and sampled by the model audit
  instead. This gap is also recorded in the README limits,
  as Ontario recorded its T4 gap.
