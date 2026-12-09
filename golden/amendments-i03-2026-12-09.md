# Amendments to golden/acts-i03.json, Dec 9, 2026

Golden-corpus amendment run on the Insurance Act, RSA 2000 c I-3
(`golden/acts-i03.json`), applying the adjudicated corrections under
the clarified MODEL.md rules (B2 continuation rule, R7) and the
completed catalogue (`src-data/catalogue.json`). Each correction was
verified against the raw source (`src-data/docs/Acts_i03.html`,
the official Alberta King's Printer HTML) before it was applied.
Four corrections were applied. Correction 2 was NOT applied: the
evidence below shows its premise contradicts the file and the raw
source. Final counts are at the end.

## 1. Subdivisions: unlabelled subdivision-class blocks record "cont:"

Applied. MODEL.md B2 as amended: a subdivision-class block
(Subsection, Paragraph, Subparagraph, Clause, Clausedef, Subclause,
Subsubclause) with no leading label is a continuation of the previous
subdivision, split off by the Word export, and records one "cont:"
subdivision in place. The file previously recorded nothing for these
blocks (its handNote 4 described them and left them unrecorded).

Method: an independent block-by-block parse of the raw HTML (written
from MODEL.md alone; the generator was not read or run). The parse
first reproduced the file exactly as it stood: all 902 section labels
match, and every section's labelled subdivisions match the file's
subs lists with zero differences, once the unlabelled blocks are set
aside. That validates the position of every inserted "cont:".

Count: 213 unlabelled subdivision-class blocks, matching the
coordinator's machine count of 213 exactly. By class: Subsection 172,
Clause 32, Subclause 7, Paragraph 2. (No Clausedef or Subsubclause
blocks occur in this document.) One "cont:" was inserted at the
recorded position of each, in the section containing it.
subdivisionCount: 4560 to 4773.

Difference note: the file's original handNote 4 put the number of
unlabelled blocks at 211. My recount is 213, the same as the
coordinator's machine count, and the parse that produced it also
reproduced every labelled subdivision in the file with no
differences, so 213 is the count I stand on. Which two blocks the
original count omitted could not be determined from the file; that
detail is unresolved, the count itself is not.

Raw-source evidence, examples of the blocks now recorded as "cont:":
the Subsection fragment completing s. 4(1), printed with no label:
"for the use or benefit of that person otherwise than as a security
interest." The one-word Subsection inside s. 122: "but". The
unlabelled formula material in s. 99: the Subsection "(50% of
(A-B)) + (C-D) where" followed by Clauses "A is the amount of
premiums collected or credited to the accounts of subscribers on
reciprocal contracts in force during the preceding calendar year in
respect of which the fund was set aside;" and its companions B, C, D.
The quoted statutory-condition statements in ss. 540, 556, 636 and
705, printed as unlabelled Subsection blocks, for example s. 540:
"MISREPRESENTATION 1 If a person applying for insurance falsely
describes the property to the prejudice of the insurer, the contract
is void as to the property in relation to which the misrepresentation
was made."

Excluded, as before: the 7 editorial NOTE blocks (Subsection class,
text opening "(NOTE: ...)") record nothing. Example, printed after
the repeal material at the end of the Act: "(NOTE: Proclaimed
repealed February 1, 2006.)" The one "cont:" already in the file is
kept: s. 576, whose second Section-class block is unlabelled and
begins "by or judgment in favour of a third party against the
insured, ...". Total "cont:" entries now in the file: 214
(213 new subdivision-class continuations plus the s. 576
Section-class continuation).

## 2. Defs: add the term "former Insurance Act" — NOT APPLIED

Not applied, because the term is already recorded in the file, in
document order, from the only definition of it in the Act. Adding it
again would have put a duplicate in a defs list that has no
duplicates, and the count would have been wrong, not corrected.

Raw-source evidence: the term is defined exactly once in the Act, at
s. 827, clause (b), a Clause block reading (italic spans shown as
printed in the HTML):

"(b) “former *Insurance Act*” means the *Insurance Act*, RSA 1980
cI-5;"

A full-text search of the raw HTML for a "former ... means"
definition returns only this clause and s. 750(1)'s "former Part 5"
(which is a different term, also already recorded). Section 778,
named in the correction as the approximate location, contains no
definition: it reads "778(1) A complainant is not required to give
security for costs in any application made or action brought or
intervened in under section 775 or 776." The definition sits at
s. 827, in Part 8, Subpart 1, under the sidenote "Definitions":
"827 In this Subpart," followed by clause (a) "continued special Act
company", clause (b) "former Insurance Act", clause (c) "special Act
company", clause (d) "unlicensed special Act company".

The file already records exactly that run, in that order, at the end
of defs: "continued special Act company", "former Insurance Act",
"special Act company", "unlicensed special Act company" (the term is
the 181st of 183, index 180). That is the document-order position of
the s. 827(b) definition. The term is recorded with the italic
markers removed, as the correction specifies.

Result: defs unchanged at 183, not 184. If the coordinator has a
second, distinct definition of this term in mind, it is not in the
King's Printer HTML for this Act, and the correction should be
re-adjudicated before anyone adds it.

## 3. External refs: Business Corporations Act resolves to Acts/B09

Applied. Verified against the completed catalogue,
`src-data/catalogue.json`, which contains the product:

"title": "Business Corporations Act", "chapter": "B-9 RSA 2000",
"status": "Office Consolidation", "page": "B09", "legType": "Acts"

so the instrument is Acts/B09. (The file's handNote 9 said the Act
was absent from the catalogue; that was true of the partial
catalogue it was written against and is no longer true.)

Raw-source evidence for the two citing sites: s. 217, clause (g):
"a central securities register set up and maintained in accordance
with section 49 of the *Business Corporations Act* as incorporated
by section 230 of this Act;" and s. 293: "Part 16 of the *Business
Corporations Act*, except section 195(3) of that Act, applies with
respect to a provincial company ...".

Changes: in externalRefs, ['body:217', 'Business Corporations Act']
became ['body:217', 'Acts/B09'] and ['body:293', 'Business
Corporations Act'] became ['body:293', 'Acts/B09'], in place.
In faults.external, both ['body:217', 'Business Corporations Act']
and ['body:293', 'Business Corporations Act'] were removed.
externalRefs count unchanged at 38; external faults 13 to 11.

## 4. Internal refs: add ['body:695', '730']

Applied. Raw-source evidence, s. 695, clause (g):

"“declaration”, except in sections 708 to 711 and 730, means an
instrument signed by the insured"

The range 708 to 711 was already recorded (four pairs). The trailing
"and 730" is a citation of s. 730 and was missing. The pair
['body:695', '730'] was inserted in document order, after
['body:695', '711'] and before ['body:695', '727'] (the next
citation in s. 695, in subclause (v) of the same definition).
internalRefs: 1100 to 1101.

## 5. Everything else unchanged

Verified after the edits: the JSON keeps the same keys, formats and
serialization (pairs as [site, target] lists, faults as [site,
target] lists). Removing every "cont:" from the amended sections
reproduces the original subs lists exactly, apart from the one
pre-existing s. 576 "cont:". No other section, definition, reference
or fault entry changed, and all pre-existing handNotes are preserved
verbatim; one handNote was appended recording this amendment and
pointing here.

## Final counts

- Sections: 902 (sectionCount 902)
- Subdivisions: 4773 (subdivisionCount 4773, was 4560)
- "cont:" entries in total: 214
- Defs: 183 (unchanged; see correction 2)
- internalRefs pairs: 1101 (was 1100)
- externalRefs pairs: 38 (unchanged; two targets resolved)
- defRefs pairs: 0
- Faults: internal 0, external 11 (was 13), defRefs 0
