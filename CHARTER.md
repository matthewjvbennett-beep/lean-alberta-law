# Steward charter and run record: Lean Alberta Law

## The job

The Alberta run of the provincial and territorial law in Lean
program, approved by Richardson Dec 8, 2026, with Alberta
prioritized second, right after the Ontario pilot: build the
Alberta repo to the same definition of complete as the federal
repo (lean-canadian-law) and the Ontario repo
(lean-ontario-law), from Alberta's official source only, and
push it as a public repo. No rules layer. Nothing posted to X
or anywhere else.

Source decision, locked by Richardson Dec 8, 2026: Alberta
publishes HTML and PDF only, no XML. The generator parses the
HTML directly into the shared internal record model (parse,
cache, emit, the federal/Ontario shape). No custom XML
intermediate is built.

## Scope

The structure layer and the reference-proof layer, for Alberta
law as published by the King's Printer:

- every statute and regulation the official catalogue lists
  as an office consolidation, in English (Alberta publishes
  no parallel French law collection), as generated Lean
  values
- kernel-proved reference checks per instrument (internal,
  external, definition references), over references extracted
  from the untagged official text by documented patterns,
  with the extraction precision measured on a hand-judged
  sample
- an executable check for duplicate designations
- a generated results folder, a full build record, branding,
  README

Out of scope: the typed rules layer; the other 11 provinces
and territories (each is its own Steward run).

## Verification standard (adopted Dec 8, 2026)

Adopted from the program brief,
`~/workspace/provincial-law-lean-BRIEF.md`, on Richardson's
order of Dec 8, 2026. The brief's text is the canonical
wording for now; the federal CHARTER will carry the canonical
text once its fix unit lands. The standard, in substance:

1. The generator declares its modeling assumptions in
   writing: what a reference belongs to, how labels are
   compared, what each block type in the source means, what
   is excluded and why. For Alberta that register is
   [MODEL.md](MODEL.md).
2. A golden corpus: a few instruments whose expected
   structure and references are written by hand from the raw
   official source by an agent who is not the generator,
   covering every block type the source has. The generator
   must reproduce them exactly, checked on every generator
   change. Alberta's golden corpus is in `golden/`, checked
   by `tools/check-golden.py`.
3. A model audit role, separate from the verifier: it starts
   from the raw source and the statute text, reads the
   generator's rules, and hunts for classes of legal material
   the rules misread, sampling by anomaly (biggest clusters,
   strangest labels, most-faulted blocks).
4. Hard gate: this repo is not judged complete while a
   declared assumption is untested, a golden case fails, or
   a model-audit finding is open. Any item open at push time
   is written into the README limits.

Alberta differences, noted explicitly as the standard
requires: the source is Word-export HTML whose structure
lives in paragraph style names, so the golden corpus tests
style-class parsing and reference extraction together; and
the corpus is English only, because Alberta publishes no
French consolidation, so there is no divergence unit.

## Completion predicate

The run is done when all of these hold, checked by an
independent verifier and a judge in fresh context:

1. The generator covers every in-scope document the official
   catalogue serves, with schedule/form context in section
   identity. Exclusions are named, with the source-side
   reason.
2. Reference checks are proved in Lean per instrument, with
   an exact fault list per instrument. Kernel proofs and
   executable checks are never blurred, and the untagged-text
   extraction is labelled and measured wherever its numbers
   appear.
3. results/ holds the full generated fault lists, counts,
   and the precision measurement.
4. The library builds and every shard checks from a clean
   state: no sorry, no native_decide, no extra axioms.
5. Branding files exist under assets/ and the SVGs render.
6. README.md states the real generated counts, the method,
   the results with honest breakdowns, the build, the
   reproduction steps, the sources with dates and licence
   terms, and the limits.
7. The repo is pushed: remote HEAD equals local HEAD, and
   the GitHub page shows the README.
8. The verification standard's hard gate holds: every
   assumption in MODEL.md is tested by the golden corpus or
   the model audit or is named open in the README limits;
   every golden case passes; no model-audit finding is open.
9. The four federal lessons are each ruled on against the
   Alberta source, in MODEL.md and by the model audit:
   block attribution (T1 to T6), combined labels split
   before any comparison (I2), table references classed
   separately from the start (B5), and section identity
   (I1). Until the audit reports per item and the golden
   corpus passes with those cases included, every count and
   fault list in this repo is PROVISIONAL.

## Unit record

To be completed at close-out. Full record in VERIFICATION.md.

- Pause record (Dec 9, 2026, 02:00 EST): on Richardson's
  order, all heavy compute in this run (generation, shard
  builds, lake runs) is paused while the federal repo's
  landing sequence runs on the shared machine. Light work
  (fetching, MODEL.md, golden hand-writing, drafting)
  continues. Stage at the pause: source route proved,
  catalogue fetch running, kernel and generator written,
  first golden case hand-written, MODEL.md and this charter
  drafted. No generation or build had run.
