# Model audit: dispositions

How each finding of MODEL-AUDIT.md (Dec 9, 2026) was closed
before this repository was judged complete. Findings ruled
(a) by the audit needed no action. Every (b) and (c) finding
is listed here; none is left open. Where a fix changed a
model rule, MODEL.md carries the corrected rule and cites
the finding.

## Scope and catalogue

- Finding 1.1 (b), status "Current" excluded: FIXED.
  MODEL.md A1 corrected. The scope predicate in
  tools/fetch.py, tools/generate.py and tools/precision.py
  is status "Office Consolidation" or "Current" with a
  document code. The 203 Current-only documents were
  fetched; the corpus holds 1,355 instruments.
- Finding 1.4, the superseded 2,286 and 3,835 enumeration
  counts: CARRIED AS A NAMED LIMIT. The audit found no
  artefact recording them; they were pre-deduplication
  listing counts from a superseded parse. The README cites
  only the evidenced chain (1,765 products enumerated;
  1,382 in-scope products; 1,380 documents fetched; one
  named PDF-only exclusion) and does not cite the two
  numbers.

## Block classes

- Finding C1 (b), SectionXSB and SectionNu treated as
  running text: FIXED. Both classes open sections
  (tools/generate.py SECTION_CLASSES); MODEL.md B1
  corrected. Regs/1971_151 now records 245 sections.
- Finding C2 (b), schedule heading classes missed: FIXED.
  schednumhead, Schednumhead and schedname handled, and a
  designation-less "Schedule" heading opens a schedule
  context; MODEL.md B3 corrected. Acts/H07 now records its
  schedules.
- Finding C4 (b), Citation0 and credit-shaped blocks
  scanned: FIXED. Citation0, schedname, Chapter0 and
  TOCContentsBold are furniture, and a block whose text is
  an amendment credit is furniture in any class;
  MODEL.md B4 and T1 corrected.
- Finding C5 (b), the "(Note:" variant escaped T6: FIXED.
  The note test is case-insensitive; MODEL.md T6
  corrected.
- Finding C (b), Subsubparagraph unnamed in B2: FIXED.
  The class is a subdivision class with the sscl kind;
  MODEL.md B2 corrected.
- Finding on A2 (b), Regname is the enabling-Act block in
  19 older regulations: FIXED. A Regname block sets the
  enabling Act like an Actname block; MODEL.md A2 carries
  the addition.

## Attribution

- Finding 2 / B6 (b), Amendingtext spans carry operative
  amendment text: FIXED as a model correction. MODEL.md
  B6 rewritten; no text was ever lost (spans flatten into
  block text), and the attribution of that material is
  T4's rule.
- Finding 3.1 (b), the 24 _unpr instruments are
  freestanding amendment material: FIXED. MODEL.md T4
  corrected; the 24 instruments are excluded and counted
  in results/counts.json under the exclusions with the
  reason stated. The amended instruments' in-force
  consolidations are in the corpus.
- Finding 3.3 (b), cross-schedule citations ("the Related
  Plan", "the Principal Plan"): RULE ADDED, extraction
  limitation NAMED. MODEL.md T2 carries the addition. The
  extraction records such citations in the citing context,
  so they appear in the fault list; the README limits name
  this.
- Finding 4 (b), schedule-context misattributions: FIXED.
  "section N of this Act" targets the body context
  (MODEL.md R3); a designation list in a unit that opens
  with a named instrument in « » markers is that
  instrument's list, recorded external (MODEL.md R2). The
  golden case acts-L21P5 was amended under this finding
  (golden/amendments-L21P5-2026-12-09.md).

## Reference rules

- Finding 6 (c), the R7 definition-reference home check
  was not implemented as declared: FIXED. The generator
  now tests the words around each definition reference
  (the same sentence before and after it) and the phrase
  after "as defined in", per MODEL.md R7. Definition
  reference faults fell from 47 to 0, and extraction
  precision was re-measured on the regenerated corpus
  (results/precision.json).
- Finding 7 (c), label-only duplicate records from
  ranged blocks: FIXED. The generator does not emit a
  second label-only record for a designation already
  emitted label-only in the same context.
- Finding 8 (c), combined "N and M" Section labels not
  split under I2: FIXED. Combined Section blocks split
  like ranged ones; the golden corpus passes with the
  split in place.
- Finding F, land-survey "sections" (4,786 of the 8,572
  first-generation internal faults): FIXED. MODEL.md R2
  carries the land-description rule; an unattributed
  citation in a township-and-meridian unit is not a
  reference.
- Finding F, "of the federal Act" citations in the two
  tax Acts: FIXED. MODEL.md R3 carries the rule; the two
  instruments that apply the federal Income Tax Act
  record those citations to the Income Tax Act (Canada).
- Finding 5, the R9 range-expansion limitation: CARRIED
  AS A NAMED LIMIT in the README, in the audit's terms
  (a range is expanded over the instrument's own printed
  section sequence where the sequence is known; Alberta
  prints repealed sections as stubs, so the limitation
  rarely bites).

## Second-round fixes (precision re-measurement)

The first precision re-measurement on the fixed generator
(106 of 120 sampled pairs correct) exposed five residual
classes, each fixed with its rule written in MODEL.md:

- Range expansion over a non-monotonic document sequence
  took everything printed between the endpoints
  (Regs/2018_040 s. 9, "sections 4 to 8", also recorded
  the interleaved 648 series): R9 now takes only
  designations whose numeric value lies between the
  endpoints' values.
- "of the former Regulation" and "of the former Act"
  were read as internal: R3 now records the unmarked
  former forms as external, as written.
- A designation list closing "and Schedule N to the
  «name»" was read as internal: R2 now attributes the
  whole list by its closing words.
- Definition references whose homes are a bylaw, an
  amended instrument ("striking out the definition"),
  a power over terms "not defined", or "that Act" were
  recorded as local: R7's home rule now names those
  forms.
- A definition reference in a federal-applying tax Act
  to a term the Act does not define was recorded as
  local: R7 now reads it as the federal Act's provision.

One sampled pair the round's judge ruled false was
re-adjudicated by the coordinator on provenance
evidence: Regs/2008_208 s. 1's external pair is genuinely
produced by its "section 1(j) of the Act" citations, and
the sample window showed the unit's opening definition
instead. A second re-adjudication (Regs/2010_105 s. 1,
"goods") was superseded by the final measurement: the
pair is produced by the "definition of “goods” in
subsection (2)" occurrence, and the final judge read
that occurrence's home as the Act's definition as
broadened by the subsection, ruling the pair false. The
final measurement's judges were instructed to judge each
pair by its producing occurrence.

## Third-round fixes (final precision measurement)

The second re-measurement (109 of 117 correct) exposed
four more evidenced forms, each fixed with its rule
written in MODEL.md: the short form "of the Code" (R3);
the nested former attribution "in section 8(1) of the
former Regulation" (R3); the enabling-Act appositive
"sections 1 to 35, or any one or more of those
provisions, of the Act" (R4); and the tax-Act definition
rule's local-marker test, which now reads only the words
around the home phrase, since a later "this Act" in the
sentence is a contrast, not the home (R7). Two further
sampled pairs are site-boundary cases, not attribution
errors: in Regs/1981_270 the printed section 44 is
classed Subsection in the source export, and in
Regs/2018_040 a charter provision's unit follows the
block classes where the printed boundary is semantic.
Section identity follows the block classes (B1, B2);
the README limits name this.

## Result of the fixes

First generation to final generation: internal faults
8,572 to 2,150; definition reference faults 47 to 0;
duplicates 164 to 81. External faults rose from 1,805 to
2,373 because citations that were previously mis-sited or
unresolved (schedule professions citing repealed Acts,
regulations citing "the Act") now resolve to their real
targets, most of which are genuinely outside the index.
The golden corpus passes 4 of 4 after the fixes, checked
on the final generator.
