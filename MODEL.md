# Modeling assumptions register: Lean Alberta Law

Written Dec 9, 2026, from the coordinator's reading of the
raw source before the first generation run, and corrected
where the corpus-wide block-class census (recorded in
results/counts.json) and the model audit contradicted it.
Each correction is marked with its audit finding, and the
audit's dispositions are recorded in
MODEL-AUDIT-DISPOSITIONS.md.

Adopted under the verification standard in CHARTER.md. Every
assumption the generator (`tools/generate.py`) makes about the
Alberta King's Printer source is declared here. Each assumption
is either tested by the golden corpus (`golden/`,
`tools/check-golden.py`), covered by the model audit, or named
as open in the README limits. The hard gate: this repo is not
complete while a declared assumption is untested, a golden case
fails, or a model-audit finding is open.

## What the source is

- A1. The official source is the Alberta King's Printer Laws
  Online catalogue (kings-printer.alberta.ca). A product is in
  scope when its catalogue status is "Office Consolidation"
  or "Current" and it carries a chapter or regulation
  designation. "Current" is the King's Printer's status for
  an instrument served as the current text of the law that
  has not been issued as an office consolidation product;
  the documents are served at the same /documents/ URLs and
  parse with the same block classes. (Scope corrected on the
  model audit's Finding 1.1, Dec 9, 2026: the "Current" class
  is current Alberta law, including the Age of Majority Act
  and the City of Lloydminster Act.) The
  document itself is served as HTML (and PDF) at
  /documents/{Acts|Regs}/{page}.html, where {page} is the
  product's document code (A14 for RSA 2000 c A-14, a01p4 for
  SA 2024 c A-1.4, 1996_272 for AR 272/96). The instrument's
  index identity ("chapter" in the Lean data) is that page
  code with its leg type, for example "Acts/A14". Two
  in-scope products' catalogue pages carry no document link
  at all, although the consolidation itself is served at the
  usual URL: the Special Days Act, SA 2022 c S-16.3 (Acts/
  S16P3), and the Traveller Protection and Destination
  Development Regulation, AR 186/2026 (Regs/2026_186). Their
  document codes are recorded as overrides in
  `tools/fetch.py`, verified live against the documents
  served at those URLs on Dec 9, 2026. Newer duplicate
  listings of a chapter whose product page carries no link
  do not exclude the chapter: the in-scope set is the set of
  distinct documents served, one per (leg type, page code).
- A2. A regulation document's `Actname` block names its
  enabling Act. The generator takes the enabling Act from that
  block, and from nowhere else. In the older regulation series
  the enabling-Act block is classed `Regname`; it is the same
  block for the same purpose (model audit, Finding C).
- A3. Alberta publishes its law in English only. There is no
  French consolidation to model, no divergence check, and the
  README says so plainly.

## What a block is

The HTML is Microsoft Word export. Structure lives in the
paragraph style names (the `class` attribute of each `<p>`).

- B1. A block whose class is `Section` (or `Section1`, the
  Rules of Court variant) opens a new section. A block whose
  class is `SectionXSB` opens a new section on the same terms:
  the XSB export variant is used for whole documents in the
  older regulation series (model audit, Finding C1). The
  single `SectionNu` block in the corpus is likewise a
  section. Its leading
  label (for example "12.", "12.1", "0.1") is the section's
  designation. A section block whose text opens with a
  parenthesized number ("1 (1) In this Act, ...", or the
  glued form "1(1) It is hereby ...", both common in this
  corpus) also carries that first subsection. A `Section` block with no label is a
  continuation of the current section and is counted as one
  "cont:" subdivision of it; before the first labelled
  section it is front matter (a preamble printed in Section
  style, as in the Municipal Government Act).
- B2. Classes `Subsection`, `Paragraph`, `Subparagraph`,
  `Clause`, `Clausedef`, `Subclause`, `Subsubparagraph` (and
  the `1`-suffixed Rules of Court variants) are subdivisions
  of the current section, labelled by their leading
  parenthesized token. (The deepest class the source prints
  is `Subsubparagraph`, not `Subsubclause`; its subdivisions
  are recorded with the sscl kind. Model audit, Finding C.) Labels are recorded as printed: decimal subsection
  labels ("(4.1)") and uppercase paragraph and subparagraph
  labels ("(A)", "(I)") are labels. A subdivision block whose
  label list carries several designations in one paragraph
  ("(2), (3) Repealed ...") records each designation as its
  own subdivision (golden case acts-A14, s. 3). The split
  applies only when every token in the leading
  comma-separated run is a valid label for the block's kind
  and the text after the run does not continue a sentence in
  lowercase, so a single-label block whose text opens with a
  list is not split. A subdivision block with no leading
  label is a continuation of the previous subdivision, split
  off by the Word export, and records one "cont:"
  subdivision. Blocks with no visible text produce nothing.
  `Definition` blocks are definitions (def).
- B3. A block in any heading class (`PartTitle`,
  `DivisionTitle`, `SubpartTitle`, `Heading`, `schednumhead`,
  `Schednumhead`, and kin) whose text starts with SCHEDULE
  opens a schedule context, named sch1, sch2, ... in order of
  appearance; a `schedname` block immediately following names
  the schedule and is furniture. A schedule heading with no
  designation ("Schedule") opens a schedule context the same
  way. A heading whose text starts with FORM and a form
  number opens a form context (form1, form2, ...). Section
  numbering restarts inside a schedule and inside a form: a
  section's identity is its context (body, schN, formN) plus
  its label. Parts and Divisions do not restart numbering in
  Alberta law, so they are headings, not contexts. (Heading
  classes corrected on the model audit's Finding C2.)
- B4. Blocks classed `Citation` (and its variant `Citation0`)
  are amendment credits (the history of the section: "RSA
  2000 cA-14 s3;2024 c12 s3"); a block whose text is an
  amendment credit is furniture whatever class the export
  gave it (model audit, Finding C4). `Sidenote` blocks are
  marginal notes. TOC classes are the table of contents.
  `Title`, `Title0`, `Chapter`, `Chapter0`, `Regtitle`,
  `Regnumber`, `Consolidate`, `Enacting`, `SectionNumber`,
  `schedname` and `TOCContentsBold` blocks are the document's
  furniture, as are `andoror` blocks (a lone "and" or "or"
  printed between clauses).
  Blocks whose text opens with an editorial note marker
  ("(NOTE: ...)", italic in the source) are the King's
  Printer's apparatus, not law (see T6). None of these
  carries law structure; all are skipped. A subdivision or
  unlabelled section block before the first labelled section
  is front matter, not a section.
- B5. Text inside `<table>` elements carries no section
  structure, so it never creates sections or subdivisions.
  References inside table text are a class of their own
  (table references), extracted with the same patterns, sited
  at the containing section, counted in results/counts.json
  and listed in results/table-refs.csv; they never enter the
  main reference classes and never enter the Lean data.
- B6. Spans classed `Amendingtext` inside blocks carry the
  operative words of an amendment to another instrument
  ("Section 1 is amended", "by striking out ... and
  substituting ..."). The parser has no span-level handling:
  it flattens every inline span's text into the text of the
  block that contains it. Inside an in-force instrument, an
  `Amendingtext` span is therefore not separated or
  skipped: its text is part of the containing block and is
  scanned for references as the containing block's text, so
  a citation in such a span is extracted as a citation of
  the instrument that prints it. The exclusion for
  amendment material is at instrument level only: a whole
  instrument that is amendment material is excluded under
  T4. (Corrected on the model audit's Finding 2: the census
  found 3,306 such spans corpus-wide, 3,175 carrying
  visible text; the audit's disposition records that no
  text was ever lost, because spans flatten into block
  text.)
- B7. Default rule for block classes not named above: the
  generator's dispatch is on a block's first class. A block
  whose first class is none of the classes the dispatch
  names (the section, subdivision, heading, and skip sets,
  and the `Actname`, `Regname`, and `Chapter` blocks) is
  treated as running text of the current section (front
  matter before the first section, or a continuation after
  it). A class the census recorded but this register does
  not name is therefore read as the current section's text,
  never dropped for being unlisted.

## Section identity

- I1. A section's identity is the pair (context, label):
  its body, schedule or form context plus its designation.
  Numbering restarts inside each schedule and form, so the
  label alone never identifies a section. Internal references
  are checked against the identities in the context they
  name (R3), in Lean as in the generator.
- I2. A combined or ranged label on one block ("69-76",
  "8 and 9") is split into the individual designations it
  covers before any count. The block's text and subdivisions
  stay with the first designation; each further designation
  is a label-only section. A label whose parts have
  different dotted prefixes ("3-1.1") is a single designation
  in a hyphenated numbering scheme, not a range, and is not
  split. A range whose endpoints cross a dotted prefix
  boundary cannot be enumerated arithmetically; it stays one
  section with its label canonicalized to the hyphen
  spelling.

## Block attribution: whose references a block's are

- T1. Amendment credits (`Citation` blocks): the citations in
  them belong to the amending instruments and to the
  instrument's history, not to the law the block sits in.
  They are excluded (B4).
- T2. A schedule that reprints another instrument (an
  agreement or a code enacted as a schedule): the reprinted
  text's references belong to the reprinted instrument. In
  this corpus they are sited in the schedule's context,
  internal references are checked only within that context,
  and external citations are recorded as the reprinted
  instrument's citations from that site. The corpus does not
  split a host instrument into two instruments. A citation
  in a reprinted schedule that names another schedule of
  the same instrument ("the Related Plan", "the Principal
  Plan") targets the schedule it names, as R3's
  named-schedule citations do; the extraction records such
  citations in the citing context, so they appear in the
  fault list, where they are identifiable (model audit,
  Finding 3.3; the limitation is named in the README).
- T3. Related-provisions material: Alberta consolidations
  print transitional and related provisions as ordinary
  sections of the host instrument itself (a "Transitional"
  section is a section of the Act, not a reprint block), so
  their references are the host's. The census and the model
  audit found no distinct related-provisions block type in
  this source.
- T4. Amendments not in force: an instrument whose catalogue
  title marks it as the unproclaimed or not-in-force
  sections of an amendment Act (page codes ending _unpr)
  is amendment material: its operative citations ("Section
  N is amended", substituted text) are citations to
  provisions of the amended instruments named in its own
  headings and Amendingtext spans, not internal references
  of the amendment Act. Such instruments are excluded from
  the corpus and counted in the exclusions, because the
  amended instruments' in-force consolidations are already
  in the corpus. An Act enacted inside an amendment Act is
  likewise a separate instrument for identity purposes.
  (Corrected on the model audit's Finding 3.1.)
- T5. Form templates inside schedules: their text belongs to
  the host instrument's schedule and is sited by its form
  context. Drafting instructions inside a form are not
  citations (R2).
- T6. Historical notes: in this source the amendment history
  is the `Citation` credit (T1). Editorial note blocks
  (a block whose text opens "(NOTE: ...)" or "(Note: ...)",
  the King's Printer's proclamation and coming-into-force
  apparatus) are the editor's apparatus, not law: they record no
  subdivision, and their text is not scanned for references,
  so a section list printed inside a note is not extracted.
  End-of-instrument notes of any other form are treated the
  same way; the census found no end-of-instrument note form
  other than the ones named here.

## What a reference is, and what it belongs to

- R1. A reference belongs to the section whose text contains
  it. Front-matter text before the first section belongs to
  a synthetic "frontmatter" context.
- R2. References are extracted from visible text only, by the
  patterns in `tools/generate.py`. Italic spans are wrapped
  in « » markers before stripping, so a citation that names
  an instrument in italics ("section 12 of the *Municipal
  Government Act*") is distinguishable from plain text. A
  name the export split into two italic spans («Sustainable»
  «Fiscal Planning and Reporting Act») is one name. A
  reference carries a provision number: a bare mention of an
  instrument by name, with no section or subsection number,
  is not a reference and is not recorded. A citation that
  names only a subdivision of the citing section ("subsection
  (2)", "clause (h)") carries no section number and is not
  recorded: it cannot dangle at section level (golden case
  acts-A14). A designation list ("sections 18, 25(2), 31(1)
  and (5), 40, ...") records one pair per designation per
  mention: subsection pins are dropped, and a bare pin group
  after a separator ("and (5)") is a continuation of the
  preceding designation and records nothing itself. Pairs are
  counted per occurrence: the same citation printed twice
  records two pairs. The word "section" in a land description
  is a land-survey unit, not a provision: an unattributed
  citation in a unit of text that is a township and meridian
  description (the unit's text contains both "township" and
  "meridian") is not a reference. Such passages are schedules
  of lands in, for example, the Non-permit Areas Regulation
  and the Fire Control Zone Regulation (model audit,
  Finding F). A designation list printed in a unit whose own
  opening names an instrument in « » markers, and which
  carries no other attribution, is a list of that
  instrument's provisions: the pairs are external references
  to that instrument (model audit, Finding 4). A designation
  list that closes with "and Schedule N to the «name»" is
  likewise that instrument's list: the closing words
  attribute the whole list.
- R3. A bare citation ("section 12", "subsection 5 (2)") is
  an internal reference to the same instrument, in the same
  context (body or the same schedule or form). A citation
  that names a schedule ("section 5 of Schedule 2") targets
  that schedule's context. A citation "of the Schedule",
  with no designator, targets the schedule context when the
  instrument has exactly one schedule (golden case
  acts-L21P5, body ss. 4 and 10 citing the Schedule's
  sections 2, 8, 4, 5, 6 and 9). A citation to a schedule, part or
  form as a whole, with no section number, is not extracted.
  Clause-form citations that carry their section number
  directly ("clause 5 (1) (b)") are internal references to
  that section. A citation of the form "section N of the
  former «X»" names the former instrument: its target is
  recorded as "former X" and is never resolved to the
  current instrument of that name. The unmarked forms "of
  the former Act" and "of the former Regulation" are
  external references recorded as written, including when
  the attribution is nested ("sections 25 and 26 in
  section 8(1) of the former Regulation"). The short form
  "of the Code" cites the code named earlier in the same
  unit in « » markers, or is recorded as written when no
  code is named there. A "(Canada)" qualifier
  printed directly after a marked name is part of the
  recorded name ("Income Tax Act (Canada)"). A citation
  "section N of this Act" is an internal reference to the
  body context, wherever it is printed, including inside a
  schedule or form (model audit, Finding 4). In an
  instrument that applies the federal Income Tax Act (the
  Alberta Corporate Tax Act and the Alberta Personal Income
  Tax Act are the corpus's instances), a citation "of the
  federal Act" is an external reference to the Income Tax
  Act (Canada); in any other instrument the target is
  recorded as written, "the federal Act". An anaphoric
  citation ("section 195(3) of that Act") takes as its
  antecedent the nearest preceding «name» in the same unit
  of text, with any "former" qualifier it carries, and is
  resolved like a marked citation to that name; with no
  antecedent in the unit, a regulation cites its enabling
  Act (R4) and a statute records the target as written.
- R4. In a regulation, "section N of the Act" with no name
  cites the enabling Act named in the document's `Actname`
  block (assumption A2). In a statute, the same words cite
  the statute itself and are internal. The attribution
  holds when an appositive intervenes ("sections 1 to 35,
  or any one or more of those provisions, of the Act").
- R5. A citation that names an instrument resolves to the
  Alberta index by name: exact normalized match first, then
  a stopword-free token-set match, with colliding token keys
  dropped. Both statutes and regulations are registered as
  citation targets, regulations also under their number
  aliases (R6).
- R6. A citation of a regulation by number ("section 5 of
  Alberta Regulation 272/96", "AR 272/96") resolves against
  the index by that number (the catalogue's chapter field,
  "272/1996", gives the alias "272/96"). A number citation
  whose number is not in the index is recorded as an
  external reference to the name as written.
- R7. A definition reference ("the definition of "owner"")
  is checked against the terms defined in the same
  instrument only (local scope). The form "TERM, as defined
  in section ...", where TERM is a term defined in the same
  instrument, is also a definition reference. Defined terms
  are harvested from `Definition` blocks and from
  definitions printed in the instrument's own running text:
  a quoted term whose statement continues, within the same
  clause, to "means" or "includes" (a short qualifier may
  intervene: ""head office", in respect of an insurer, means
  ..."; a second quoted term joined by "and" or "or" shares
  the verb: ""shareholder" and "incorporator" include
  ..."), to "has the meaning set out in ...", or to "does
  not include", is a definition wherever it sits, in a
  Section or a subdivision block (golden case acts-A14,
  s. 0.1; a section's own opening text, "2(1) For the
  purposes of this Act, "adjuster" means ...", is harvested
  the same way). The harvested term is the quoted text with
  the italic markers removed. A harvested term is recorded
  in the instrument's defined terms only; the block that
  carries it keeps its structural subdivision label. Two
  forms are not definitions of this instrument: a mention
  ("a reference to "this Act" includes ...") and a
  definition stated for another instrument's purposes ("For
  the purposes of the «Other Act», "warranty provider"
  means ..."). A definition reference whose own words place
  the definition in another instrument is not a local
  definition reference and is not recorded as one. The
  words that place it elsewhere include a definition a
  council may make by bylaw, a definition struck out by an
  amendment provision (its home is the amended instrument),
  a power to supply definitions for terms stated to be not
  defined, and a definition placed in "that Act". In an
  instrument that applies the federal Income Tax Act (R3),
  a definition reference to a term the instrument does not
  define, placed in a numbered provision with no local
  marker, is read as the federal Act's provision.
- R8. Labels are compared as exact strings after whitespace
  normalization. "12.1" and "12.10" are different sections;
  no numeric comparison is done.
- R9. Citation ranges ("sections 5 to 9") are expanded to
  each designation in the range, as with combined labels
  (I2). The expansion runs over the instrument's own section
  sequence in the citing context, in document order, so a
  range whose span contains a decimal designation includes
  it ("sections 599 to 609" includes 604.1, and "sections 1
  to 15.1" runs 1 to 15 and 15.1). Only designations whose
  numeric value lies between the endpoints' values are
  taken from the sequence: where a document's order is not
  monotonic (an interleaved reprint block, as in the two
  Municipal Government Act companion regulations whose body
  sequence runs 4, 648, 648.001, ..., 648.2, 5, ...),
  "sections 4 to 8" means the sections numbered 4 to 8.
  When an endpoint is not
  in the sequence, the range is expanded arithmetically
  when both endpoints share a shape; when neither applies,
  the two endpoints are recorded. A designation inside a
  range's span that the consolidation does not contain is
  not recorded.

## What is excluded, and why

- E1. Catalogue products that are not office consolidations
  of statutes or regulations (kits, manuals, subscriptions,
  gazette products, annual volumes) are out of scope by the
  A1 rule; the catalogue fetch records every product and its
  status, so the excluded set is auditable.
- E2. Duplicate catalogue products for the same document
  (the same Act listed under two ISBNs) are counted once;
  the duplicates are recorded in the fetch manifest and in
  results/counts.json.
- E3. Table text never enters the main reference classes or
  the Lean data (B5).
- E4. Amendment credits (B4/T1): provenance, not law
  structure.
- E5. Documents the catalogue lists but the document server
  does not serve (an HTTP error or the server's 404 page)
  are named in results/counts.json with the reason, if any
  occur.

## Rules layer (fork addition, Dec 10, 2026)

The structural layer above models where provisions are and what
they point at. The rules layer (`AbLaw/Rules/`) models what a
small block of provisions requires. Its assumptions are listed
here; its theorems are facts about the encoding, not legal
conclusions.

Block `bca-approvals`: Business Corporations Act, RSA 2000,
c B-9, what approvals the Act requires and where its rule is
only a default. Consolidation as published on the King's Printer
page fetched Dec 10, 2026 (sha256 and date are in
`sources/Acts_B09.sections.json`). The HTML page states no
"current as of" date. The King's Printer's PDF office
consolidation of the same chapter, downloaded Dec 11, 2026,
states "Current as of September 2, 2026". The HTML and the PDF
have not been compared with each other, so that date is recorded
as the PDF's, not as a checked fact about the HTML extract.

What is taken from the text, and checked by code:

- V1. Every `quote`, every override's `words` and every
  variation's `words` is found word for word in the cited
  section of the pinned extract. Only runs of whitespace are
  folded; curly quotes and non-breaking hyphens are kept.
- V2. Every section cited exists in the structural layer's model
  of the Act, and every override target that names a provision
  exists.
- V3. A document may vary a rule only where the variation table
  records it, and every entry in that table is backed by quoted
  words.

Counting assumptions:

- C1. Votes and shares are whole numbers. Fractional shares are
  outside the model.
- C2. Votes are counted ballots, not a show of hands.
- C3. Votes cast are votes for plus votes against. Abstentions
  are not votes cast.
- C4. A resolution needs at least one vote cast to pass at a
  meeting.
- C5. "A majority" must be exceeded; "not less than 2/3" may be
  met exactly.
- C6. One body of shareholders votes together, plus each class
  or series entitled to vote separately; both must meet the
  threshold.

Readings adopted where the text does not settle the point (the
lawyer approved these on Dec 10, 2026):

- L1. No document lowers a shareholder threshold the Act sets.
  A document threshold is an additional test (s. 6(3)).
- L2. Where several documents each require more votes, all must
  be met.
- L3. A clause in a unanimous shareholder agreement raising the
  vote to remove a director takes effect; the same clause in the
  articles does not (ss. 6(4), 109(1)).
- L4. The articles may set a quorum as the bylaws may (s. 6(2));
  if both do and differ, the model gives no answer. Where a
  section names only the articles (ss. 106(4), 139(1)), no other
  document is treated as able to do the same.
- L5. When a unanimous shareholder agreement takes a power from
  the directors, the shareholders decide by the rule the
  agreement states; if it states none, the model gives no answer
  (s. 146(7) does not say).
- L6. The written route of s. 141(2.1) is a separate way to pass
  any resolution of a corporation that is not a reporting
  issuer, applied to each body that must approve. Where a
  document requires more votes for the matter, only a resolution
  signed by all is accepted.
- L7. For a matter on which every share votes (ss. 183(3),
  189(3), 190(4)), every share counts toward quorum.

Limits found on the independent second reading (Dec 10, 2026),
recorded and not yet modelled:

- X1. `approved` is for one corporation. An amalgamation is adopted
  only when each amalgamating corporation has approved (s. 183(5)).
- X2. Removal of a director covers a director elected by the
  shareholders generally, and assumes the special meeting s. 109(1)
  requires. A director elected by one class or series (s. 109(2))
  or under s. 106(9) (s. 109(4)) is not modelled. Where a
  unanimous shareholder agreement states its own removal rule the
  model gives no answer.
- X3. The dissent right for an amendment restricting the issue or
  transfer of shares is given to every holder; s. 191(1)(a) gives
  it to holders "of that class". Dissent is also removed where
  s. 192(7) or s. 242 applies; neither is encoded.
- X4. The short-form matter is s. 184(1) or (2). Section 187
  (extra-provincial wholly-owned subsidiary) and the directors'
  change of a number name (s. 173(3), encoded as a rule) are not
  matters.
- X5. Section 6(3) also lets the articles or a unanimous
  shareholder agreement require more votes of directors. The model
  has no voting rule for directors, so such a clause is not
  modelled. Where the articles or bylaws restrict borrowing
  (s. 103(1)) the model gives no answer.
- X6. A unanimous shareholder agreement's restriction of a
  directors' power is treated as a transfer of the whole decision
  to the shareholders (s. 146(1)(c) allows restriction "in whole
  or in part"). An agreement may also exclude s. 146 as a whole
  (s. 146(9)); the transfer is hung on s. 101(1). Sections
  146(2) to (6) (deemed parties, the purchaser's fair-value right)
  are not encoded.
- X7. A threshold a document sets for a matter is applied to the
  separate class votes as well as to the shareholders together.
  Thresholds are fractions of votes cast; a clause framed as a
  share of outstanding shares cannot be expressed.
- X8. Classes and series are a flat list. A class vote and a
  series vote by the same holders cannot both be represented.
  Written resolutions take one count of shares; the caller applies
  it to each body that must approve.
- X9. The cap on additional directors (s. 106(4)) is a separate
  check, not part of `approved`.
- X10. Sections 138(2) to (4) (quorum through the meeting, the
  sole holder) and s. 140 (show of hands unless a ballot is
  demanded) are not encoded.

Inputs the model does not decide: whether property is "all or
substantially all"; whether a sale is in the ordinary course of
business; whether a class or series is entitled to vote
separately (the s. 176(1) categories, "affected differently");
whether a corporation is a reporting issuer; whether a directors'
resolution was validly passed (the sections encoded state no
voting majority for directors); what a clause in the articles,
the bylaws or a unanimous shareholder agreement means and whether
it is valid.

Outside the block altogether: securities-law minority approval
(MI 61-101), stock exchange rules, the regulations under the Act,
Court orders under ss. 143, 193 and 242, share terms and
shareholder agreements that are not unanimous, lender and other
contractual consents, directors' duties. Not yet encoded from the
Act: election of directors and filling of vacancies (ss. 106,
111), auditors, s. 38, liquidation and dissolution beyond
s. 211(1) and (2), and arrangements (s. 193 sets no threshold;
the Court does).

### Wave 2: the director level (Dec 11, 2026)

Rules for ss. 27.1, 102, 114(2), 114(8), 115, 117(1), 120(6),
120(8), 120(8.1), 121(a), 180(2), 187(4) and 211(1) to (2) are in
the same block. The model is
`AbLaw/Rules/BcaApprovalsDirectors.lean`; the worked examples are
`golden/rules/bca-approvals-directors.md` (D1 to D32), approved by
the lawyer on Dec 11, 2026 with the readings below. An
independent second reading the same day changed D1 (decided by
the lawyer the same day) and added D7 to D9 and Y7, which await
the lawyer's confirmation.

Assumption that is not in the Act:

- A1. The Act states no majority needed for a directors'
  resolution and no casting vote (whole-text search for the
  phrases, not a full read). The model assumes: a quorum is
  present, and more directors vote for than against; a tie
  fails; no casting vote. A document that states its own voting
  rule gives no answer.

Readings adopted (the lawyer's call, approved as drafted):

- D1. "A majority of the number of directors appointed"
  (s. 114(2)) is counted on the number of seats: the directors in
  office plus the vacancies. The first approved reading counted
  on the directors in office; the second reading pointed to
  ss. 106(8) and 111(2), which contemplate directors in office
  who are not a quorum, and the lawyer decided on Dec 11, 2026 to
  count the seats. Where the articles give a minimum and a
  maximum number of directors, which number is the number of
  seats is an input. s. 114(8) (a sole director, no vacancy)
  applies whatever a document says.
- D2. A director barred from voting by s. 120(6) counts toward the
  quorum (s. 120(8)(a)). A cautious reading treats that paragraph
  as protecting the contract, not as a quorum rule.
- D3. "All the directors entitled to vote on that resolution"
  (s. 117(1)) excludes a director barred by s. 120(6).
- D4. Where every director is barred, the model says only that the
  directors cannot approve by a vote. It does not say the contract
  is valid or void.
- D5. A bylaw is in force between the directors' resolution and
  the next meeting of shareholders (s. 102(3)), including a bylaw
  that changes the quorum.
- D6. A unanimous shareholder agreement that takes a power from
  the directors takes it outside ss. 115 and 121: nothing the
  directors or a delegate do then suffices, and the wave 1 model
  says how the shareholders decide.

- D7. A count that includes the vote of a director barred by
  s. 120(6) gives no answer, not "fails". The exception in
  s. 120(6)(a) ("only to the extent that") gives no answer.
- D8. s. 121(a) for officers: the unqualified clauses of
  s. 115(3) give a definite no; the qualified clauses (c) and (e)
  give no answer; a document on officers' powers gives no answer.
- D9. A restatement within s. 180(2)(a) may be approved by the
  directors or by special resolution.

Limits:

- Y1. Disclosure of the interest (s. 120(1) to (5), (7)) and
  "reasonable and fair" (s. 120(8), (8.1)) are not modelled. The
  model answers who may vote and whether a quorum exists.
  Whether a contract or an interest is "material" is an input.
- Y2. Confirmation of a bylaw "as amended" (s. 102(2), (3)) is not
  modelled; a shareholder vote either confirms or rejects.
  Whether a later bylaw has "substantially the same purpose or
  effect" is an input.
- Y3. Sections 102(1), 117(1) and 121 yield to the articles, the
  bylaws or a unanimous shareholder agreement. Where a document
  speaks, the model gives no answer for ss. 102 and 117; for
  s. 121 it has no input, so an officer's authority is stated on
  the Act's default only.
- Y4. Section 6(3) lets the articles or a unanimous shareholder
  agreement require more votes of directors or of shareholders.
  The variation table records it for each wave 2 vote, but wave 2
  does not carry the document's threshold: a raised vote gives no
  answer (inputs `votingRule`, `shareholderVotesRaised`).
- Y5. For s. 187 only the Alberta corporation's approval is
  modelled. Sections 211(2.1) and (3) are not encoded.
- Y7. A shareholder vote on a bylaw that does not confirm it is
  treated as a rejection; a bylaw submitted but not voted on has
  no stage in the model. `quorum` in a document is a number, not
  a fraction. Whether a share split fits a maximum number of
  shares in the articles is not modelled. Written resolutions of
  a committee are not modelled.
- Y6. Committees of directors: quorum and voting inside a
  committee are not modelled, only what a committee may not do.

## Test status (Dec 9, 2026, close-out)

- Golden corpus: `golden/`, checked by
  `tools/check-golden.py` on every generator change. Four
  cases (acts-A14, regs-1996_272, acts-i03, acts-L21P5),
  all passing on the final generator. The known gap (no
  hand-written T2 reprint or T4 not-in-force case at
  hand-writable size) is recorded in golden/README.md and
  in the README limits.
- Model audit: run Dec 9, 2026 (MODEL-AUDIT.md). Every
  finding is closed in MODEL-AUDIT-DISPOSITIONS.md; the
  corrected rules above carry its finding numbers.
- Precision of the extraction patterns (R2): measured on
  the final generator by hand-judged stratified samples,
  final figure 112 of 116 (96.6 percent) in
  results/precision.json. Recall is not measured and is
  not claimed.
