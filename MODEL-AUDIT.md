# Model audit: Lean Alberta Law

Audit run Dec 9, 2026, by the model audit role (separate from
the generator author and from the verifier, per CHARTER.md).
Method: anomaly sampling. Every finding below is evidenced
from the raw source (`src-data/docs/*.html`, the official
Alberta King's Printer HTML), read against the generator's
declared rules in MODEL.md and its implementation in
`tools/generate.py`. Counts cited from `results/counts.json`
and `src-data/cache.json` were recomputed independently from
the cache during this audit (the internal fault total of
8,572 reproduces exactly).

Dispositions: (a) model correct as implemented; (b) model
rule wrong or incomplete, corrected rule stated in MODEL.md
language; (c) generator deviates from the model, deviation
stated.

Headline: the corpus's structure and golden cases are sound,
but the audit finds one scope exclusion that removes real
current law (Finding 1.1), one section class the parser
treats as running text in 253 documents (Finding C1), one
schedule-heading family the parser never opens as a context
(Finding C2), and a fault list in which roughly three
quarters of the 8,572 internal faults are model misreads,
not dangling citations (Section F).

## 1. Catalogue enumeration and scope (Named item 1)

### 1.1 The "Current" status class is current Alberta law and is excluded: (b)

- Evidence: `src-data/catalogue.json` holds 1,765 products:
  1,244 "Office Consolidation", 209 "Current", 292 with no
  status (kits, manuals, subscriptions, gazette products:
  correctly out of scope under E1), 13 "Not Yet in Force",
  7 "Awaiting Proclamation" (unproclaimed: correctly out of
  scope for a corpus of law in force).
- The 209 "Current" products carry document links to 205
  distinct documents; only 2 of those documents are also
  served under an "Office Consolidation" product. 203
  distinct documents are excluded by the A1 rule and by
  nothing else.
- The excluded documents are served as law at the usual URL
  and are current Acts and regulations. Verified live from
  the raw source for the named example: the City of
  Lloydminster Act, SA 2005 c C-13.5 (catalogue ISBN
  0779736516, status "Current", chapter field "C-13.5
  2005"), served in full at
  /documents/Acts/C13P5.html: "CITY OF LLOYDMINSTER ACT ...
  1 In this Act, (a) "approved enactment" means an Act or
  regulation ... 12 The Lloydminster Municipal Amalgamation
  Act is repealed." It is not in the corpus.
- The class is not marginal or obsolete. It includes the
  Age of Majority Act (RSA 2000 c A-6), the Factors Act
  (RSA 2000 c F-1), the Frustrated Contracts Act (RSA 2000
  c F-27), the Family Day Act (RSA 2000 c F-4), the
  Appropriation Act, 2026 (SA 2026 c 1), and 160
  regulations (for example AR 60/2017, Forest and Prairie
  Protection Regulation; AR 193/2016, Pharmaceutical
  Equipment Control Regulation).
- Corrected rule, in MODEL.md language: "A1 (corrected). A
  product is in scope when its catalogue status is "Office
  Consolidation" or "Current" and it carries a chapter or
  regulation designation. "Current" is the King's Printer's
  status for an instrument served as the current text of
  the law that has not been issued as an office
  consolidation product; the documents are served at the
  same /documents/ URLs and parse with the same block
  classes." Until this lands, the README must name the
  exclusion honestly: 203 served documents of current
  Alberta law are not in the corpus.

### 1.2 The 69 product pages with no document link: (a)

- 67 "Office Consolidation" products carry no document
  link. Every one is a newer duplicate listing of a covered
  document: the audit matched all 67, by title and chapter
  designation, to a paged product for the same document
  (sample: "Administrative Penalty Regulation
  (Environmental Protection and Enhancement Act)", chapter
  23/2003, no link, duplicates Regs/2003_023, chapter
  23/2003; "Adult Guardianship and Trusteeship Act",
  chapter "A-4.2 2008", duplicates Acts/A04P2). A1's
  distinct-documents rule handles this class correctly.
- The 2 fetch.py OVERRIDES were verified against the served
  documents. `src-data/docs/Acts_S16P3.html` opens "SPECIAL
  DAYS ACT" (the Special Days Act, SA 2022 c S-16.3).
  `src-data/docs/Regs_2026_186.html` opens "AR 186/2026
  TRAVELLER PROTECTION AND DESTINATION DEVELOPMENT
  REGULATION". Both documents are what their catalogue
  entries name. (a)

### 1.3 The PDF-only exclusion: (a)

- Regs/1963_546, Uniform System of Accounting for Natural
  Gas Utilities (AR 546/1963), is the single named
  exclusion in results/counts.json. The fetch manifest
  records "HTTP Error 404: Not Found" for the HTML
  document; no HTML file exists in src-data/docs. This is
  exactly the E5 case: named, with the source-side reason.
  (a) One caution for the README: the catalogue product
  itself exists and names the regulation, so the limit is
  "served as PDF only, HTML 404", not "not law".

### 1.4 The earlier numbers 2,286 and 3,835: not reconstructable

- No artefact in the repo records either number. The saved
  evidence supports only: 1,765 products (every fetch log
  line reads "list-all: 1765 products", and every alpha
  letter also totals 1,765); 1,244 Office Consolidation
  products; 1,177 distinct in-scope documents; 1,176
  fetched.
- The one earlier artefact, src-data/catalogue-partial-
  paused.json (1,485 products, 280 failures), shows what
  the first enumeration was counting differently: its
  status parser had not yet stripped the "Related Act ..."
  suffixes and page furniture from the status field, so
  statuses were recorded as strings like "Office
  Consolidation Related Act Forests Act ..." (610 products)
  and in ~200 cases as the whole page tail. Any count built
  on that parse (products plus failures plus related-Act
  listings, or link counts before ISBN deduplication) is a
  count of catalogue listings and page furniture, not of
  documents. 2,286 and 3,835 cannot be decomposed exactly
  from what survives; the honest README limit is that those
  two numbers were pre-deduplication listing counts from a
  superseded catalogue parse and are not reproducible, and
  only the 1,765 / 1,244 / 1,177 / 1,176 chain is
  evidenced. No finding is left open beyond that statement:
  the numbers must not be cited.

## 2. Amendingtext spans, MODEL.md B6 (Named item 2): (b)

- Census: 3,306 `Amendingtext` spans corpus-wide; 3,175
  carry visible text. B6's premise ("in the samples read by
  hand these spans carry whitespace only") is false
  corpus-wide.
- Evidence (Acts/2019ch18_unpr, Ensuring Fiscal
  Sustainability Act, 2019, Unproclaimed Sections Only):
  spans read "The Alberta Health Care Insurance Act is
  amended by this section.", "Section 1 is amended", "(a)
  by adding the following after clause (j):", "Section 8 is
  repealed and the following is substituted:".
- No text is lost: the generator's block parser flattens
  span text into the containing block's text, so the words
  are scanned like any other block text. The model rule is
  nonetheless wrong, and the error is not harmless: the
  span text is amendment text about another instrument, and
  scanning it as the amendment Act's own text is one source
  of the _unpr fault class (Finding 3.1).
- Corrected rule: "B6 (corrected). Spans classed
  `Amendingtext` inside blocks carry the operative words of
  an amendment to another instrument ("Section 1 is
  amended", "by striking out ... and substituting ...").
  The text is part of the containing block for extraction,
  but a citation inside Amendingtext material is a
  citation to a provision of the amended instrument, not
  of the instrument that prints it (see T4)."

## 3. The T-rules against the corpus (Named item 3)

### 3.1 T4 is false for a whole instrument class: the "(Unproclaimed / Not in Force Sections Only)" Acts: (b)

- The catalogue's Office Consolidation set includes 24
  instruments whose titles end "(Unproclaimed Sections
  Only)", "(Not in Force Sections Only)" or "(Unproclaimed
  and Not in Force Sections Only)" (page codes ending
  _unpr). Their entire content is amendment text directed
  at other Acts, printed before it is in force. T4's claim
  ("unproclaimed amendments are not printed as replacement
  text blocks in the samples read") does not survive this
  class: the samples read were the wrong samples.
- Evidence (Acts/2019ch18_unpr): s. 1(1) "The «Alberta
  Health Care Insurance Act» is amended by this section.",
  then subsections "(2) Section 1 is amended", "(3) Section
  6 is amended" as Subsection blocks, with the substituted
  text in Amendingtext spans. The generator records
  "section 1", "section 6" and the substituted provisions'
  numbers as internal references of the amendment Act.
  These 24 instruments carry 493 of the corpus's internal
  faults, and an unknown further share of their 1,100+
  internal references resolve by accident against the
  amendment Act's own small section sequence.
- Corrected rule: "T4 (corrected). An instrument whose
  catalogue title marks it as the unproclaimed or
  not-in-force sections of an amendment Act is amendment
  material: its operative citations ("Section N is
  amended", substituted text) are citations to provisions
  of the amended instruments named in its own headings and
  Amendingtext spans, not internal references of the
  amendment Act. Such an instrument is either modelled as
  amendment material (its citations recorded against the
  amended instruments) or excluded and counted; it is not
  modelled as an ordinary Act." The coordinator must pick
  one treatment and write it into MODEL.md before numbers
  publish; the audit's recommendation is exclusion with a
  count, because the amended instruments' in-force
  consolidations are already in the corpus.

### 3.2 T3, transitional and related provisions: (a) with one exception

- Ordinary transitional sections are ordinary sections of
  the host, as T3 says; samples in the control set (Section
  9 below) confirm the treatment. The exception is the
  _unpr class above, which is not transitional material in
  a host Act but freestanding amendment material; T3 does
  not cover it and T4 as corrected must.

### 3.3 T2, reprint schedules: (b)

- Reprint schedules exist and are material. Acts/P41
  (Public Service Pension Plan Act) prints whole pension
  plans as schedules: Schednumhead "Schedule 5", Heading
  "Management Employees Pension Plan Provisions", then
  Section "2(1) On January 1, 1994, all persons who had any
  pensionable service accrued under the old plan...".
  Acts/J00P5 prints four pension plans as Schedules 1 to 4
  (48, 47, 46 and 6 sections). These are reprinted plan
  texts, and T2's rule (references checked only within the
  schedule's context) is the right rule for them, but two
  qualifications are evidenced:
  - The schedule contexts for P41 were never opened
    (Finding C2), so its plan sections are recorded as body
    sections and its plan references are checked against
    the Act's body: the rule cannot operate until the
    heading classes are fixed.
  - A reprinted text can cite across schedules by name.
    Evidence (Regs/1995_203, Teachers' Pension Plans Act
    regulation, Schedule 2 s. 62, from the hand-judged
    precision sample): the text cites "section 62 of the
    Related Plan", which in Schedule 2 means Schedule 1
    (the Principal Plan). The mechanical same-context rule
    records a Schedule 2 internal reference and faults it.
    Corrected rule: "T2 (addition). A citation in a
    reprinted schedule that names another schedule of the
    same instrument ("the Related Plan", "the Principal
    Plan") targets the schedule it names, as R3's named-
    schedule citations do."

## 4. Citations from schedule contexts (Named item 4): (b)

Three distinct misattributions are evidenced, on top of the
correct same-context behaviour the golden case acts-L21P5
tests:

- "of this Act" printed inside a schedule. R3 has no rule
  for the phrase; the scanner's fall-through records an
  internal reference in the citing (schedule) context.
  Evidence (Acts/F11P3, Schedule "Formulas for Tax Credit
  Amounts", s. 1): "The total estimated tax credit amount
  referred to in section 4(3)(a) of this Act is the amount
  determined by the formula". Recorded as (sch1, 4); the
  Act's body s. 4 is the target. Corpus measure: of the 771
  internal faults sited in schedule contexts, 234 have
  targets that exist as body sections of the same
  instrument. Corrected rule: "R3 (addition). A citation
  "section N of this Act" is an internal reference to the
  body context, wherever it is printed, including inside a
  schedule or form."
- Designation lists under a named instrument inside a
  schedule. Evidence (Acts/a38p5, All-season Resorts Act,
  Schedule 1): Section "1 «Environmental Protection and
  Enhancement Act»", Clause "(a) sections 1, 2, 3, 3.1, 16,
  17, 18, 25, 26, 28, 32(3), 35, 37(1)(d)... and 38, (b)
  sections 39 and 40, (c) sections 41 to 43...". The
  designations belong to the named Act; the scanner, which
  attributes a list only to a name that follows it, records
  them as internal references of a38p5. This one instrument
  contributes 262 internal faults, 259 of them from
  schedule sites; the same shape recurs in its Schedule 2
  (Public Lands Act) and Schedule 3 (Water Act), and in the
  precision sample's row 0 (Acts/a38p5 sch1:10 listing
  sections of the «Remediation Regulation» (AR 154/2009)
  named in the section's own heading). Corrected rule:
  "R2 (addition). A designation list printed in a unit
  whose own heading or opening block names an instrument
  in « » markers, and which carries no other attribution,
  is a list of that instrument's provisions: the pairs are
  external references to that instrument."
- Cross-schedule anaphora ("the Related Plan"): Finding
  3.3 above.

What is genuine in the schedule faults: citations to
sections the schedule itself does not contain and the body
does not either (for example Acts/J00P5 sch1:34 citing
sch1:14.1 and sch1:4.1, where the plan text's own decimal
sections were repealed) are genuine dangling citations
inside reprinted texts, correctly faulted once the context
is right.

## 5. Range expansion, R9 (Named item 5): (a), with the limitation measured

- Sequence expansion works on the sampled decimal-crossing
  ranges. Evidence: Acts/C22, "sections 10.1 to 16.1": the
  recorded targets are exactly the consolidation's sequence
  span 10.1, 10.11, 10.2, 10.3, 11, 12, 12.1, 12.2, 13,
  13.1, 13.2, 14, 15, 16, 16.1. Acts/A20, "sections 8 to
  8.4": recorded 8, 8.1, 8.2, 8.3, 8.4. Acts/M26, the
  "sections 599 to 609" span includes 604.1 and the 602.xx
  decimals, as MODEL.md's example claims.
- The declared limitation (a designation inside a range's
  span that the consolidation does not contain is not
  recorded) rarely bites in this corpus, for a source
  reason the audit verified on samples: Alberta
  consolidations print repealed sections ("13 and 14
  Repealed 2019 c15 s25."), so repealed designations are in
  the sequence and are recorded. In the three large Acts
  scanned span by span (M26, i03, E12), no sampled range
  had a gap in its sequence span. The limitation is real
  but, on this evidence, small; it must stay in the README
  limits with that wording.
- The converse error does occur and belongs to Finding 4:
  when neither endpoint is in the citing sequence, the
  arithmetic fallback invents pairs. In Acts/a38p5's
  Schedule 1, "(c) sections 41 to 43" (of the Environmental
  Protection and Enhancement Act) records 41, 42, 43 as
  internal references of a38p5. That is the named-list
  misattribution, not an R9 defect in own-instrument
  ranges.

## 6. Definition harvest and definition references (Named item 6): (c)

- MODEL.md R7 states the rule correctly: "A definition
  reference whose own words place the definition in another
  instrument is not a local definition reference and is not
  recorded as one." The generator does not implement it.
  Its only guard (DEFREF_HOME in tools/generate.py) checks
  the first ~90 characters after the reference, up to the
  first period, for a «name» or one of three named Acts.
  Homes stated in any other form pass through and are
  recorded as local definition references.
- Evidence from the fault list and the hand-judged
  precision sample (results/precision-notes.md: only 14 of
  40 sampled definition references are true local
  references):
  - Acts/a15 s. 14, definition of "eligible dividend": the
    printed words are "In the application of section 89 of
    the federal Act for the purposes of this Act, (a) the
    definition of "eligible dividend" in subsection (1)
    shall be read as..." The definition is subsection 89(1)
    of the federal Income Tax Act. Recorded as a local
    definition reference; it is one of the 47 defRef faults.
    The same federal-Act pattern accounts for most of a15's
    and a30's defRef faults (11 of the 47).
  - "registry services" in Regs/2003_221 s. 1: the printed
    words are ""registry service" means any service
    included in the definition of "registry services" as
    set out in section 1 of Schedule 12 to the Act". The
    definition lives in Schedule 12 to the Government
    Organization Act. Recorded as a local definition
    reference and faulted; the same term faults in
    Regs/2000_120, Regs/2002_320, Regs/2005_183 and
    Regs/2018_106.
  - Enabling-Act homes: "the definition of "consumer" is in
    section 1(1)(b) of the Act" (Regs/2005_246, Regs/
    1999_192) and like forms account for most of the
    remaining sampled false definition references.
- Consequence: of the corpus's 106 definition references,
  the measured precision is about one third; of the 47
  defRef faults, the large majority are not missing local
  definitions but external definitions misrecorded as
  local. The fault count is therefore not evidence about
  Alberta drafting; it is evidence about this pattern.
  Deviation, stated for the coordinator: extend the
  generator's home check to the forms the precision notes
  enumerate ("of the Act", "of the federal Act", "in
  section ... of Schedule ... to the Act", a «name» or a
  named Act anywhere in the same sentence, and the
  declared-in-force federal regulations in Regs/2002_177),
  or record such references as external definition
  references; R7 itself needs no change.
- Harvest side (over- and under-collection of defined
  terms), sampled outside the golden corpus: the
  Rules of Court regulation (Regs/2010_124, the corpus's
  only Clausedef document, 86 blocks) harvests correctly,
  including pointer definitions ("«"Act" in Part 9,
  Division 7 means Part 3 of the «International Conventions
  Implementation Act»..."). No over-collection was found in
  the sampled Section and subdivision blocks beyond the
  reference-side error above; one under-collection shape
  is evidenced by the a15 text itself: definitions stated
  by application of the federal Act ("the following
  definitions apply instead of the definitions of "general
  rate income pool"...") are federal definitions and are
  correctly not harvested as local terms, which is why the
  corresponding references fault under the current pattern
  rather than resolving. Disposition for the harvest rules
  proper: (a).

## 7. Duplicate designations (Named item 7)

164 duplicate (context, label) pairs. Sampled classes, in
size order:

- Schedule sections recorded as body sections, because the
  schedule context was never opened (Finding C2): Acts/
  H07, 24 duplicate pairs; Acts/P41, 12; Acts/A25, body:1
  and body:2 (its Schedule's ss. 1 and 2 printed after a
  bare "Schedule" heading: "1 The minimum monthly
  disposable income amount..."). These are parsing
  artifacts, not duplicate printings. Disposition: (b),
  via Finding C2.
- Amendment Acts that enact a new Act inside a Part: Acts/
  2025ch10_unpr has two distinct printed s. 2 blocks with
  real subdivisions (6 and 2 subdivisions): block 13, "2(1)
  The «Alberta Evidence Act» is amended by this section.",
  and block 91, "2 A provincial health agency or provincial
  health corporation shall provide emergency health
  service...", the opening section of an enacted Act inside
  the amendment Act. The document genuinely prints two
  s. 2s in different enacted instruments; the model has no
  context for "an Act enacted within an amendment Act", so
  both land in body. Genuine duplicate printings, missing
  context rule. Disposition: (b); the corrected T4 rule in
  Finding 3.1 is where this belongs (an enacted-Act part is
  a separate instrument for identity purposes).
- Label-only duplicates from ranged and repealed-list
  blocks: Regs/1993_365 has 16 duplicate pairs, all
  label-only with zero subdivisions on both records (for
  example body:19.2 twice). These are produced when two
  ranged or list blocks expand over the same designations.
  No text is lost and no reference changes target, but the
  section count is inflated by the second record.
  Disposition: (c), minor: the generator should not emit a
  second label-only record for a designation it has
  already emitted label-only in the same context; the
  duplicate check itself is working as designed by
  reporting them.
- No sampled case was one section split into two records
  by a heading or sidenote block between its halves: in
  every sampled split-looking case the two records had
  independent printed labels. That feared artifact does
  not occur in the sample.

## 8. The four federal lessons (Named item 8, CHARTER unit 9)

- Block attribution (T1 to T6): ruled (b) overall. T1
  holds for the Citation class but fails for its two
  variant classes (Finding C4). T2 holds in intent, fails
  in operation until schedule contexts open, and needs the
  cross-schedule addition (Finding 3.3). T3 holds for
  ordinary transitional sections. T4 is false for the
  _unpr instrument class (Finding 3.1). T5 holds on samples
  (form regs' Section0, SectionCitation and SectionNu
  blocks are form text and are treated as the host's
  running text, which is the T5 treatment). T6 holds for
  "(NOTE:" blocks (248 occurrences) but not for the
  "(Note:" variant (14 occurrences, Finding C5).
- Combined labels (I2): ruled (c). The rule is right; the
  generator splits ranged labels and multi-label
  subdivision blocks, but not a combined section label
  printed as two numbers in one block (Finding C3).
- Table references (B5): ruled (a). Table text creates no
  sections or subdivisions; 608 table references are
  extracted, counted separately and listed in
  results/table-refs.csv, and never enter the Lean data.
  Verified on the heaviest table documents: in Regs/
  1971_151, 225 of 235 Section-class blocks sit inside
  tables (well-rate tables headed "Pool Average", "Basic
  Well", "Well Depth - M", "Rate - m3 Per Day") and are
  correctly table text; in Regs/2021_191 all 7,370
  MsoHeader blocks in the corpus sit inside its chemical
  tables and are table units. One caution: B5 is also what
  makes the SectionXSB loss in Finding C1 easy to miss,
  because a document can look table-heavy while its real
  sections sit in the XSB class outside the tables.
- Section identity (I1): ruled (a) as a rule, (b) in
  coverage. The (context, label) pair is the right identity
  and the golden case acts-L21P5 proves it where contexts
  are detected. Where a schedule heading class is missed
  (Finding C2), identities collapse into body and the pair
  degrades to the label alone, which is exactly the
  failure I1 exists to prevent; 24 duplicate pairs in
  Acts/H07 alone are the measurable symptom.

## C. Class census: every class in results/counts.json accounted for

Generator treatment key: S = opens a section; D =
subdivision; K = skipped as furniture; H = heading (context
check); R = falls through to running text (appended to the
current section's text, or to front matter before the first
section, and scanned for references); T = reaches the
parser only inside tables, as table units.

- Section (67,863, S), Section1 (643, S): B1 classes. (a)
- C1. SectionXSB (1,556 blocks, 253 documents): R. (b)
  These are section blocks. Evidence (Regs/1969_305): "2
  The Public Service Pension Board is authorized to make
  the following adjustments in pensions:", "3(1) The
  adjustment in pension under section 2, clause (a) is
  payable from October 1, 1969." Evidence (Regs/1971_151,
  Oil and Gas Conservation Rules): "1.100 An applicant
  for...", "1.110 Where an application for a transfer of a
  licence or approval is made...": 172 SectionXSB blocks in
  this document against 8 recorded sections; the document
  has about 400 printed rules and the corpus records 8
  sections, with 76 of its references sited at
  "frontmatter" because no Section-class block had yet
  opened a section. Citations to XSB sections (for example
  to rule 1.100) dangle, and XSB sections' own citations
  are sited at whatever section or front matter precedes
  them. Corrected rule: "B1 (addition). A block whose
  class is `SectionXSB` opens a new section, on the same
  terms as `Section`: the XSB export variant is used for
  whole documents in the older regulation series." This is
  the single largest structural loss in the corpus: 1,556
  section blocks in 253 documents, concentrated in the
  pre-2000 regulations.
- Subsection (92,532, D), Subsection1 (4,642, D), Paragraph
  (4,299, D), Subparagraph (371, D), Clause (145,334, D),
  Clausedef (86, D, one document, Regs/2010_124), Subclause
  (38,885, D), Definition (0 in the census; in SUB_KINDS
  but never printed): B2 classes. (a)
- Subsubparagraph (39 blocks, 9 documents): R. (b) MODEL.md
  B2 names `Subsubclause`; the class the source actually
  prints for the deepest subdivision is `Subsubparagraph`.
  Evidence (Acts/2026ch03_unpr): "(A) is a spouse or
  common-law partner of the individual, or", "(B) has
  attained the age of 18 years...". The text is still
  scanned, so no reference is lost, but no subdivision is
  recorded: subdivision counts understate by these blocks
  wherever they occur (Acts/a15 and Acts/a30 among them).
  Corrected rule: "B2 (correction). ... `Subsubparagraph`
  (not `Subsubclause`, which the source does not print)
  are subdivisions of the current section..."
- C2. Schedule-heading classes: ScheduleTitle and FormTitle
  are in the generator's heading set but appear 0 times in
  the census. The classes the source actually prints for
  schedule headings are: Heading with SCHEDULE text (H,
  works when the text carries a designation); schednumhead
  (29 blocks, Acts/H07 only) and schedname (27, Acts/H07):
  R; Schednumhead (22 blocks, 8 documents: Acts/I05,
  Acts/I06, Acts/M15, Acts/P17, Acts/P41 among them): R.
  (b) Evidence (Acts/H07, block 2406): schednumhead
  "Schedule 1", schedname "Profession of Acupuncturists",
  Sidenote2 "College and records", Section "1(1) On the
  coming into force of this Schedule, a society
  incorporated under the «Societies Act»...". The
  generator opens no context: Acts/H07 records nsched 0
  and 516 body sections for an Act with 29 schednumhead
  schedule headings, and its schedule sections duplicate body
  labels (24 duplicate pairs) and aggregate their
  references onto body sites (220 external faults sited at
  "body:9" are the sum of many printed s. 9s). Also missed:
  a Heading whose whole text is "Schedule" with no
  designation (Acts/A25, block 380: Heading "Schedule",
  then Section "1 The minimum monthly disposable income
  amount..."), which SCHED_HEAD's required designation
  cannot match. Corrected rule: "B3 (correction). A block
  in any heading class (`PartTitle`, `DivisionTitle`,
  `SubpartTitle`, `Heading`, `schednumhead`,
  `Schednumhead`) whose text starts with SCHEDULE opens a
  schedule context; a `schedname` block immediately
  following names it and is furniture. A schedule heading
  with no designation ("Schedule") opens the instrument's
  one schedule context, sch1." The H07 external faults
  themselves (171 to the Dental Disciplines Act, 100 to the
  Health Disciplines Act, and the other repealed profession
  Acts) are genuine citations in transitional schedule
  text to Acts the Health Professions Act repealed; they
  are correctly external faults once sited in their
  schedules, and are not a model error.
- Heading (4,780, H), PartTitle (2,315, H), DivisionTitle
  (1,483, H), SubpartTitle (31, H, one document Acts/i03):
  (a), subject to C2.
- Citation (29,427, K): (a). C4. Citation0 (839 blocks, 23
  documents): R. (b) These are amendment credits in the
  "0" export variant, identical in form to Citation:
  "2019 c20 s9;2020 c23 s6;2022 c19 s5" (Acts/2019ch20_
  unpr), "2020 c35 s7;2021 c10 s4;2022 cC-26.7 s71.1;2022
  c21 s39; AR 217/2022" (Acts/2020ch35_unpr). Treated as
  running text, they are appended to the current section
  and scanned, contrary to T1. The practical damage is
  small (credit strings rarely contain the word "section";
  no sampled Citation0 block does), but the rule breach is
  exact. Corrected rule: B4's furniture list gains
  `Citation0`. The junk class s91 (1 block, Acts/w15) is
  the same shape: its text is a credit, "RSA 2000 cW-15
  s10;2002 c27 s7;2009 cA-31.5 s80; 2020 c32 s3(6)",
  treated as running text. Same correction, by class
  shape: any block whose text is an amendment credit is
  furniture, whatever its class.
- C3. Combined section labels printed as two numbers: not a
  class but a label shape the census cannot show. (c)
  Evidence (Acts/J00P5, Schedule 1): Section block "13 and
  14 Repealed 2019 c15 s25." The generator's LABEL_RE takes
  "13"; s. 14 is never recorded, and J00P5 sch1:34's
  citation of section 14 faults. Evidence (Acts/M26):
  "24 and 25 Repealed 2022 c16 s9(7).", "131 and 132
  Repealed 2013 c9 s3.", "486 and 487 Repealed...",
  "506 and 506.1 Repealed...", 8 such blocks in this Act
  alone. MODEL.md I2 names exactly this shape ("8 and 9")
  as split before any comparison; the generator splits it
  only for subdivision blocks and for labels captured as a
  single token, not for a Section block whose label is
  followed by " and N". Deviation stated for the
  coordinator. The junk class "91" (1 block, Acts/w15) is
  this shape in a junk class: "74 and 75 Repealed 2017 c25
  Sched. 2 s38.", both sections lost.
- Sidenote (21,286, K), Sidenote2 (5,510, K), SidenoteXSB
  (16,040, K): (a).
- Title (1,178, K), Title0 (757, K), Chapter (403, K),
  Consolidate (756, K), Enacting (351, K), TOCTitle
  (1,009, K), TOCContents (40,203, K), TOCPartTitle
  (2,207, K), TOCDivisionTitle (1,438, K), TOCHeading
  (1,906, K), TOCSubpartTitle (30, K), andoror (2,075, K),
  tablesection (1,136, K; in practice T, all sampled blocks
  are inside tables): (a).
- Actname (744, enabling source): (a) for the documents
  that print it. Regname (19 blocks, 19 documents): R. (b)
  In the older regulation series the enabling-Act block is
  classed `Regname` and sits in exactly the Actname
  position: Regs/2001_045 prints Consolidate, Title0
  "ALBERTA REGULATION 45/2001", Regname "Oil and Gas
  Conservation Act", Title "ORPHAN FUND DELEGATED
  ADMINISTRATION REGULATION". The generator reads the
  enabling Act "from that block, and from nowhere else"
  (A2) and never sees Regname, so these 19 regulations
  record enabling "" and every "section N of the Act" in
  them is recorded against the literal target "the Act".
  The external fault list shows the cost: 223 external
  faults have target "the Act", and the top contributors
  are exactly the Regname regulations (Regs/2001_045: 43,
  Regs/2000_118: 31, Regs/2001_095: 30, Regs/2001_205: 23,
  Regs/2001_070: 20, Regs/2001_122: 20). Corrected rule:
  "A2 (addition). In the older regulation series the
  enabling-Act block is classed `Regname`; it is the same
  block for the same purpose."
- C5. Comment (17 blocks, 6 documents): R. (b) One sampled
  block is the King's Printer's apparatus in a third
  dress: Regs/2000_168, "(Note: Section 33 of the Act
  provides that the bylaws in this Schedule apply only
  until they are repealed or replaced...)". T6 covers
  "(NOTE: ...)" and the generator's NOTE_RE is
  case-sensitive; "(Note:" (14 occurrences corpus-wide,
  against 248 for "(NOTE") escapes it, and the note's
  "Section 33 of the Act" is scanned. The remaining
  Comment blocks are form instructions (Regs/2018_179:
  "Do not attach any additional material or evidence to
  this dispute note to counterclaim."), correctly running
  text under T5. Corrected rule: "T6 (addition). The
  editorial note marker is printed "(NOTE:" or "(Note:";
  both are apparatus."
- Chapter0 (16): R. Furniture ("Chapter A-26.8") appended
  to front matter; no references can arise from it.
  Treatment harmless, class unnamed in B4. (a) in effect;
  the coordinator may add it to the furniture list for
  completeness.
- TOCContentsBold (8, Acts/E11): R. Table-of-contents
  lines ("84 Evidence of registration") in a bold variant
  B4 does not name; they land in front matter and contain
  no citations. (a) in effect, same completeness note.
- Preamble (54, 21 documents): R. Preamble text lands in
  front matter and is scanned, which is R1's treatment of
  front matter; the Alberta Bill of Rights preamble
  (Acts/A14, a golden case) names the Parliament of Canada
  and no numbered provision, so no reference arises. (a);
  B1 mentions preamble only in Section style and should
  name the class.
- MsoNormal (8,888, 100 documents), MsoHeader (7,370, 1
  document), MsoListParagraph and its CxSp variants (396,
  3 documents), tableclause (60), tablesubclause (35),
  tableparagraph (7): in every sampled case these blocks
  are inside tables (T) and are correctly table units.
  Where a MsoListParagraph block sits outside a table
  (Regs/1995_130: "1.2 Net value of the Deceased's estate
  in Alberta") it is probate-form numbering, not a
  statutory section, and running-text treatment is right.
  (a)
- Normal (99, 18 documents): sampled blocks are inside
  tables (Acts/E13 rate tables: "1.", "1.01", "1.1"). (a)
- Schedule (27, 2 documents): sampled blocks are inside
  tables (Regs/2007_106 schedule grid: "2RA", "3RA",
  "4RA"). No sampled Schedule-class block is a schedule
  heading. (a) on the evidence; the heading risk the task
  named lives in C2's classes, not this one.
- Section0 (23, 4 documents), SectionCitation (24, 3),
  SectionNu (1): form and schedule furniture in form
  regulations (Regs/2001_196: "CANADA ) IN THE MATTER OF A
  PENSION..."), treated as running text under T5. (a),
  with one exception: the single SectionNu block is a real
  section, Regs/1973_060 (Timber Management Regulation)
  "2 The general rate of timber dues payable under this
  Schedule with respect to a month in which dues
  determination activity occurs is determined by...", lost
  as a section. One block; the class belongs in the C1
  correction's family. (b), negligible size.
- Default (71, 2 documents): diagram text in railway
  regulations (Regs/2009_338: "NORMAL POSITION REVERSE
  POSITION"), not in a table, appended to the current
  section and scanned; it contains no citations. (a) in
  effect.
- Heading2 (4, Regs/2002_124): ordinary headings
  ("Registration", "Titles"), no context effect. (a)
- StyleHeadingTimesNewRoman (1, Regs/2004_136): a form
  heading ("Written Statement"). (a)
- Clauseandoror (2, Acts/t06), Subclauseandoror (1,
  Acts/M26): lone "and"/"or" blocks, the andoror shape in
  variant classes; appended as running text, which changes
  nothing (the words carry no citation). B4 names only
  `andoror`. (a) in effect.
- Assented (1, Acts/S00P5): the enacting formula in a
  variant class, front matter. (a) in effect.
- Junk numeric classes "2" (1, Regs/1997_014: a
  Consolidate line), "31" (1, Regs/2002_151: "31 Reduction
  of amount payable", a sidenote-shaped heading line),
  "91" (see C4/C3): no structure lost except the "91"
  case noted. (a) except as noted.

## F. The 8,572 internal faults: how much is genuine

Decomposition by evidenced class (fault rows are counted
per occurrence, as R2 requires; classes below are disjoint
by instrument or by site, except where noted):

- Land-survey "sections": 4,786 faults (56 percent) come
  from two regulations alone. Regs/2000_053 (Non-permit
  Areas Regulation): 2,395 faults from 2,606 internal
  references, in a 3-section regulation whose Schedule is a
  land description: "Sections 1 and 2, sections 11 to 16
  inclusive and sections 19 to 36 inclusive ... TOWNSHIP
  41 RANGE 5 ... Part of the southwest quarter of section
  33 lying generally south of main local road". Regs/
  2005_029 (Fire Control Zone Regulation): 2,391 faults;
  its s. 1 establishes zones by metes and bounds:
  "Commencing at the southeast corner of section 5 of
  township 1, range 27, west of the 4th meridian; thence
  northerly along the east boundaries of the said section 5
  and sections 8, 17, 20 and 29...". These are Dominion
  Land Survey sections (a township has sections 1 to 36),
  not provisions of any instrument. MODEL.md has no rule
  that distinguishes them. Disposition: (b). Corrected
  rule: "R2 (addition). The word "section" in a land
  description is a land-survey unit, not a provision: a
  citation whose passage is a township, range and meridian
  description (the words "township", "range", "meridian",
  "quarter" governing the passage, as in a schedule of
  lands) is not a reference. Such passages are schedules
  of lands in, for example, the Non-permit Areas
  Regulation and the Fire Control Zone Regulation." The
  coordinator must turn that into a testable pattern; the
  audit's judgement is that a passage-level test (survey
  vocabulary in the same unit) is the honest form, since a
  bare "section 33" is genuinely ambiguous out of context.
  Genuine references inside these two regulations are few
  and are not faults (for example Regs/2005_029 s. 1 citing
  "section 14 and ... section 21 of the Forest and Prairie
  Protection Act", correctly external).
- Schedule-context misattributions (Finding 4): 771 faults
  are sited in schedule contexts; of these, the a38p5
  named-list class accounts for 259 and the "of this Act"
  class for most of the 234 whose targets exist in the
  body. Call this class about 500 faults, overlapping the
  row above only in instrument, not in rows.
- The _unpr amendment Acts (Finding 3.1): 493 faults.
- Federal-Act incorporations: Acts/a15 (Alberta Corporate
  Tax Act) 277 faults and Acts/a30 (Alberta Personal
  Income Tax Act) 175. The printed form is "section 261 of
  the federal Act", "subsection 261(4) of the federal Act",
  "sections 65 to 68 and 110.1 of the federal Act" (a15
  s. 85, per the precision sample). No LA pattern matches
  "of the federal Act", so the pairs fall through to
  internal. Disposition: (b). Corrected rule: "R3
  (addition). In an instrument that applies the federal
  Income Tax Act (the Alberta Corporate Tax Act and the
  Alberta Personal Income Tax Act are the corpus's
  instances), a citation "of the federal Act" is an
  external reference to the Income Tax Act (Canada)."
  About 450 faults, plus a share of both Acts' resolving
  references that resolve by accident.
- Lost sections (Findings C1, C2, C3): citations to
  sections the parser never recorded fault, and the lost
  sections' own citations are sited elsewhere and fault at
  higher rates. Regs/1971_151 alone contributes 472 faults
  (8 recorded sections, about 400 printed rules); Regs/
  1973_060 contributes 129, with its schedule land and dues
  text sited in body sections. This class is at least 600
  faults and cannot be bounded exactly until C1 and C2 are
  fixed and the corpus regenerates.
- The remainder, roughly 1,700 to 2,100 faults spread over
  the other 1,100+ instruments, is where genuine dangling
  citations dominate: citations to repealed sections that
  are not printed even as repealed stubs, to sections of
  former instruments recorded under R3's former rule in
  internal dress, decimal cross-references to provisions
  enacted after the citing consolidation's currency date,
  and plain drafting references to provisions that do not
  exist. The audit sampled this tail through the control
  set and the precision sample and found no further class
  in it.

Summary judgement: at most about a quarter of the 8,572
internal faults are genuine dangling citations in the
source. About 56 percent are one unmodelled use of the word
"section" (land survey), and most of the rest are the
attribution and lost-section classes above. The external
faults (1,805) are by construction mostly genuine
out-of-index targets (278 to the Criminal Code (Canada),
171 to the repealed Dental Disciplines Act in H07's
schedules, and so on), except the 223 "the Act" faults from
the Regname class (Finding C, Regname) and 15 "that Act"
faults where a statute's anaphoric citation has no
antecedent in its unit (R3 records the target as written;
those 15 are honestly reported as faults of the extraction,
not of the source).

## 9. Control sample: (a)

- Acts/A04P2 (Adult Guardianship and Trusteeship Act) and
  Regs/2010_124 (Rules of Court regulation): an independent
  reparse during this audit reproduces the cache exactly
  (163 sections and 1,068 subdivisions; 679 sections and
  4,112 subdivisions). Ordinary sections in ordinary
  instruments are parsed as the model declares.
- The four golden cases pass (results/golden-check.txt:
  acts-A14, acts-L21P5, acts-i03, regs-1996_272, 4 of 4),
  and the audit found no raw-source evidence contradicting
  any golden expectation.
- Acts/F04 (Family Day Act) is absent from the corpus: it
  is one of the Finding 1.1 "Current" exclusions, which is
  how the control sample surfaced it.

## Disposition index

(a) model correct as implemented: scope sub-items 1.2,
1.3; T3 (ordinary cases); R9 ranges (Item 5); definition
harvest rules (Item 6, harvest side); B5 table references;
I1 as a rule; the control sample; and the census classes
marked (a) above (Section, Section1, all B2 classes except
Subsubparagraph, Citation, sidenotes, furniture, TOC,
andoror, Actname, and the in-table classes).

(b) model rule wrong or incomplete, corrected rule stated:
1.1 (A1 scope, "Current"); B6 (Amendingtext); 3.1 (T4,
_unpr instruments); 3.3 (T2 cross-schedule addition); Item
4 (R3 "of this Act", R2 named-instrument lists); C1 (B1,
SectionXSB; and SectionNu); C2 (B3, schednumhead,
Schednumhead, schedname, designation-less "Schedule"); B2
Subsubparagraph name; C4 (B4, Citation0 and credit-shaped
junk classes); A2 Regname; C5 (T6, "(Note:"); Section F
land-survey "section" (R2 addition); federal-Act citations
(R3 addition); Item 7's enacted-Act duplicates (via T4).

(c) generator deviates from the model: Item 6 (R7
definition-reference home check not implemented as
declared); C3 (I2 combined section labels "N and M" not
split); Item 7's label-only duplicate records from ranged
blocks (minor).

Counts: 14 findings disposed (b), 3 disposed (c), the rest
(a). No finding is left unclear. The one item the audit
could not settle from the source is the decomposition of
the superseded numbers 2,286 and 3,835 (Finding 1.4): the
evidence for what they counted was not kept, and the
honest README limit is stated there.
