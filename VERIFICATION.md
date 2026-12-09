# Verification record: Lean Alberta Law

Close-out, Dec 9, 2026. This file holds the independent
verifier's recount, the per-item rulings on the checks the
coordinator assigned, and the per-unit verdict on the
CHARTER completion predicate. The verifier worked in a
fresh context, is not the generator's author, not the
model auditor, and not a precision judge. The recount was
done with the verifier's own parser, written from
MODEL.md and run over the cached official source
(`src-data/docs/*.html`); it does not import or run
`tools/generate.py`. Scratch code lived in
`verify-scratch/` and was deleted after the run; the
numbers below are its measured output.

## Independent verifier: checks 1 to 9

1. Scope: PASS. Recount from `src-data/catalogue.json`
   under MODEL.md A1 as corrected (status "Office
   Consolidation" or "Current", with a document code):
   1,765 products enumerated; 1,382 in-scope products;
   1,380 distinct documents (462 Acts, 918 regulations);
   2 duplicate catalogue products. This matches
   `src-data/manifest.json` exactly (inScope 1,382,
   uniqueDocs 1,380, duplicates 2, errors 1; fetched
   cached 1,176 + ok 203 + error 1 = 1,380). Exclusions
   in `results/counts.json` (27) reproduce exactly, in
   order, from the verifier's own scope pass: 2 duplicate
   products, 24 `_unpr` instruments (T4), and 1 document
   not fetched, Regs/1963_546 (Uniform System of
   Accounting for Natural Gas Utilities, AR 546/1963,
   manifest error "HTTP Error 404: Not Found"; no HTML
   file for it exists in `src-data/docs`). Final corpus:
   1,355 instruments (438 Acts, 917 regulations). The
   two fetch.py OVERRIDES were title-checked against the
   cached HTML: `Acts_S16P3.html` opens "SPECIAL DAYS
   ACT" (Special Days Act, SA 2022 c S-16.3) and
   `Regs_2026_186.html` opens "AR 186/2026 TRAVELLER
   PROTECTION AND DESTINATION DEVELOPMENT REGULATION"
   (AR 186/2026). Both are the named instruments at their
   derived URLs.
2. Recount: PASS, exact. The verifier's own parser
   (block flattening from paragraph style classes,
   B1 to B6 structure, I1/I2 labels, R1 to R9 reference
   scanner) recounts from the cached HTML: 1,355
   instruments (438 Acts, 917 regulations), 48,716
   sections, 291,024 subdivisions, 44,189 internal
   reference pairs, 14,956 external reference pairs, 36
   definition reference pairs, and table references 603
   (411 internal, 191 external, 1 definition). Every
   number matches `results/counts.json` exactly. The
   match is not only in totals: per instrument, the
   section lists (context, label, subdivisions), defined
   terms, and every reference pair list agree with the
   generator's cache record for record, with zero
   differing instruments, and the block-class census
   agrees on all 71 classes.
3. Faults: PASS, exact. Recomputed from the verifier's
   own recount under the MODEL.md fault semantics:
   internal 2,150, external 2,373, definition references
   0, duplicates 81, reproduced row for row and in order
   against `results/faults-internal.csv`,
   `results/faults-external.csv` (all 2,373 in the single
   class "named instrument not in the Alberta index",
   matching counts.json's externalBreakdown), and
   `results/faults-defRefs.csv` (empty). `duplicates.csv`
   holds the same 81 rows (13 Acts, 68 regulations): one
   row per duplicated (context, label) designation per
   instrument; the CSV orders designations sorted within
   each instrument, the verifier's document-order list is
   the same set. `results/table-refs.csv` reproduces row
   for row in order (603).
4. Build: PASS. `results/build-log.txt` records the
   library PASS and 27 PASS lines, one per `Gen/` shard,
   with no FAIL entry (the only "FAIL" string in the file
   is the log's own prose sentence). The verifier
   re-checked four shards solo with `lake env lean`,
   each exit 0: `Gen/regulations-12.lean` (the largest
   shard by file size, 336 KB, and a regulations shard),
   `Gen/acts-04.lean`, `Gen/regulations-01.lean`, and
   `Gen/acts-02.lean`; `lake build AbLaw` also completed
   successfully on the verifier's run. Tree grep over
   `AbLaw/`, `Gen/` and `AbLaw.lean`: no `sorry`, no
   `native_decide`, and no Mathlib import anywhere (the
   single grep hit for "Mathlib" is a comment in
   `AbLaw/Basic.lean` stating there is none).
5. Golden: PASS. The verifier ran `tools/check-golden.py`
   itself: 4 of 4 cases pass (acts-A14, acts-L21P5,
   acts-i03, regs-1996_272). Hand recount of one case
   from the raw HTML: Acts/L21P5 has 140 `<p>` blocks;
   the verifier's block-by-block count gives 21 sections
   (12 body, 9 sch1) and 80 subdivisions (28 body, 52
   sch1), and the per-section subdivision lists are
   identical to `golden/acts-L21P5.json`
   (subdivisionCount 80, sectionCount 21).
6. Precision: PASS. Recomputed from
   `results/precision-verdicts.json` against
   `results/precision-sample.csv`: 116 judged (40
   internal, 40 external, all 36 definition references),
   112 true positives, precision 0.9655 (96.6 percent);
   by stratum internal 37/40 (92.5 percent), external
   40/40 (100 percent), definition references 35/36
   (97.2 percent). Every figure matches
   `results/precision.json`, and the README quotes the
   same 96.6 percent with the same stratum figures.
7. README: PASS, no mismatches. Every number in
   README.md was checked against `results/counts.json`,
   the fault CSVs, or `results/precision.json`: 1,355
   instruments (438 Acts, 917 regulations), 48,716
   sections, 291,024 subdivisions, 59,181 cross
   references (44,189 internal, 14,956 external, 36
   definition), 603 table references (411/191/1), faults
   2,150 internal (Acts 566, regulations 1,584), 2,373
   external (Acts 1,634, regulations 739) with every
   named target count exact (Income Tax Act (Canada)
   549, Criminal Code (Canada) 283, Canadian Charter of
   Rights and Freedoms 63, National Defence Act (Canada)
   34, Dental Disciplines Act 149, Health Disciplines
   Act 101, Chiropractic Profession Act 31, Dental
   Profession Act 28, "the former Act" 122, "the former
   Regulation" 49, "the federal Act" 57), definition
   faults 0, duplicates 81 (Acts 13, regulations 68),
   precision 96.6 percent (116 sampled, 112 true), the
   catalogue chain (1,765 products, 1,382 in-scope
   products, 1,380 distinct documents, 2 duplicates, 24
   `_unpr` exclusions, 1 PDF-only exclusion). The limits
   section states every required item: English only with
   no French layer or divergence check; extraction
   precision measured, recall not measured; the external
   check at instrument level; the definition check at
   local scope; table references their own class, not
   checked in Lean; the PDF-only exclusion (AR 546/1963);
   the 24 excluded `_unpr` instruments; the
   cross-schedule citation limitation (T2); the R9 range
   limitation; the block-class site-boundary note (the
   printed section 44 of the Coal Conservation Rules,
   AR 270/81); and the golden corpus's T2/T4 gap. The
   superseded figures 2,286 and 3,835 appear only in the
   limits note that disowns them (one occurrence, in
   README.md's limits), nowhere as counts.
8. Federal lessons: PASS per item.
   (1) Block attribution: PASS. MODEL.md rules T1 to T6
   per block type, as corrected by the audit (Citation
   and Citation0 credits excluded, Amendingtext under
   T4, editorial notes under T6, Regname under A2), and
   the verifier's recount, which implements those rules,
   reproduces the corpus exactly. The golden corpus
   contains no amendments-not-in-force case and no
   reprinted-schedule case; the gap is named in the
   README limits and in `golden/README.md`, and both
   classes are covered by the model audit's sampling
   (Findings 3.1 and 3.3) and by the `_unpr` exclusion
   count. One documentation slip, not a model error:
   `golden/README.md`'s gap note swaps two rule numbers,
   calling a reprint schedule "(T4)" and an
   amendments-not-in-force block "(T3)"; in MODEL.md
   the reprint rule is T2 and the not-in-force rule is
   T4, and the README limits names them correctly.
   (2) Combined and ranged labels: PASS. I2 splits
   combined and ranged labels ("69-76", "8 and 9",
   "605 to 607") into individual designations before
   any count; the verifier's recount implements the
   split (including the label-only duplicate guard and
   hyphen canonicalization of unexpandable ranges) and
   reproduces every section count exactly.
   (3) Table references: PASS. B5 classes table
   references separately from the start: 603 pairs,
   counted in counts.json, listed in
   `results/table-refs.csv`, reproduced row for row by
   the verifier, and never in the main reference classes
   or the Lean data.
   (4) Section identity: PASS. I1's (context, label)
   pair is the identity in MODEL.md, in the verifier's
   recount, and in the data; the numbering-restart case
   is in the golden corpus (acts-L21P5: body sections
   1 to 12 and Schedule sections 1 to 9 as distinct
   sections), hand-recounted by the verifier above.
9. Audit loop: PASS. MODEL-AUDIT.md disposes 14 findings
   (b) and 3 findings (c), the rest (a); every (b) and
   (c) finding has a disposition in
   MODEL-AUDIT-DISPOSITIONS.md, and the mandated
   spot-checks match the current state: the scope rule
   in the code (the predicate status "Office
   Consolidation" or "Current" with a document code
   appears in `tools/fetch.py`, `tools/generate.py` and
   `tools/precision.py`); the T4 exclusion in
   counts.json (24 excluded entries carrying the T4
   reason, produced by the `_unpr` page-code test in the
   generator); and the R7 home check in the code (the
   generator tests the sentence window before and after
   each definition reference for another instrument's
   home, per MODEL.md R7). The corrected rules are
   written into MODEL.md with their finding citations
   (A1, A2, B1, B2, B3, B4, B6, T2, T4, T6, R2, R3, R7,
   R9). One stale summary, noted for the record: the
   dispositions' closing paragraph gives the
   first-to-final fault movement as internal 8,572 to
   2,156 and external 1,805 to 2,370, and Finding 6's
   disposition says definition faults fell "47 to 1";
   those are the figures of an intermediate regeneration.
   The final generation's figures, which the verifier
   reproduced exactly, are internal 2,150, external
   2,373, definition faults 0. No finding's disposition
   depends on the stale figures.

## Branding and reproduction (supporting checks)

- Branding: `assets/flag.svg`, `assets/banner.svg` and
  `assets/favicon.svg` all parse as XML; `assets/banner.png`
  is a valid PNG at 1280 by 640, as the README states.
- REPRODUCE.md's chain (fetch, generate, build) matches
  the tools and file layout in the repo.

## CHARTER completion predicate: per-unit verdict

- Unit 1 (coverage, context, named exclusions): PASS.
  The verifier's scope recount gives 1,380 distinct
  in-scope documents and 1,355 corpus instruments; all
  27 exclusions are named with reasons in counts.json.
- Unit 2 (reference checks proved per instrument, exact
  fault lists, layers never blurred, extraction labelled
  and measured): PASS. Fault lists reproduced exactly
  from the verifier's own extraction; precision measured
  at 96.6 percent and quoted wherever the numbers appear.
- Unit 3 (results complete): PASS. counts.json, all five
  CSVs, the precision files, and the build log are
  present and mutually consistent.
- Unit 4 (clean build, no sorry, no native_decide, no
  extra axioms): PASS. Build log 27 of 27 shards PASS
  plus the library; the verifier's four solo shard
  re-checks and library build each exit 0; no sorry, no
  native_decide, no Mathlib import in the tree.
- Unit 5 (branding): PASS. All files under `assets/`
  exist; the three SVGs parse as XML and the banner PNG
  is 1280 by 640.
- Unit 6 (README exact and honest): PASS. Every number
  checked matches counts.json, the CSVs, or
  precision.json; the limits section is complete (check
  7 above).
- Unit 7 (pushed, remote HEAD equals local HEAD): FAIL.
  The workspace copy has no `.git` directory and no
  remote, so no push exists to verify and remote HEAD
  cannot be shown equal to local HEAD. This is the one
  unit the delivered material does not satisfy; it is a
  push step outstanding, not a defect in the build.
- Unit 8 (the hard gate): PASS. Every golden case passes
  (4 of 4 on the verifier's own run); no model-audit
  finding is open (every (b)/(c) finding is disposed in
  MODEL-AUDIT-DISPOSITIONS.md and the corrected rules
  are in MODEL.md); the two named golden gaps (T2
  reprint schedules, T4 not-in-force material) are
  written into the README limits and covered by the
  model audit's sampling.
- Unit 9 (the four federal lessons ruled per item):
  PASS. Block attribution T1 to T6, combined labels
  split before comparison (I2), table references their
  own class (B5), and section identity as (context,
  label) (I1) are each ruled on in check 8 above, in
  MODEL.md, and by the model audit.

## Judge's verdict (Dec 9, 2026)

Ruled in a fresh context by the judge, who is not the
generator author, not the model auditor, not a precision
judge, and not the verifier. The judge read CHARTER.md and
the verifier's report above, and spot-checked the tree
directly; the checks below are the judge's own where a
cheap direct check exists.

- Unit 1 (coverage, context in section identity, named
  exclusions): PASS. `results/counts.json` gives 1,355
  instruments (438 Acts, 917 regulations) and names all 27
  exclusions with reasons (2 duplicate products, 24 T4
  `_unpr` instruments, 1 unfetched document, AR 546/1963);
  section identity is (context, label) throughout the data
  and MODEL.md I1.
- Unit 2 (reference checks proved per instrument, exact
  fault lists, kernel proofs and executable checks never
  blurred, untagged extraction labelled and measured):
  PASS. The shards hold 4,065 theorems, exactly 3 per
  instrument for 1,355 instruments, proved by `decide`;
  duplicates are labelled an executable check in the
  README wherever the count 81 appears; the README and
  results state the extraction is measured, not proved,
  at 96.6 percent precision.
- Unit 3 (results complete): PASS. `results/` holds
  counts.json, faults-internal.csv (2,150 rows),
  faults-external.csv (2,373 rows), faults-defRefs.csv
  (0 rows), duplicates.csv (81 rows), table-refs.csv
  (603 rows), precision.json, precision-sample.csv (116
  rows), precision-verdicts.json, golden-check.txt, and
  build-log.txt; the judge's own line counts match
  counts.json exactly.
- Unit 4 (clean build, no sorry, no native_decide, no
  extra axioms): PASS. Build log records the library PASS
  and 27 of 27 shard PASS lines; the judge's own re-check
  of `Gen/acts-02.lean` with `lake env lean` exited 0;
  the judge's grep over `AbLaw/`, `Gen/`, and
  `AbLaw.lean` found no `sorry`, no `native_decide`, and
  no `axiom` declaration.
- Unit 5 (branding): PASS. `assets/` holds flag.svg,
  banner.svg, favicon.svg, flag.png, and banner.png; all
  three SVGs parse as XML on the judge's check, and
  banner.png is a valid PNG at exactly 1280 by 640.
- Unit 6 (README exact and honest): PASS. The judge
  checked the README's counts against counts.json, the
  fault CSVs, and precision.json (1,355 instruments,
  48,716 sections, 291,024 subdivisions, 59,181
  references, 603 table references, faults 2,150 / 2,373
  / 0, duplicates 81, precision 96.6 percent on 116
  judged); it states the method, the build, reproduction
  steps via REPRODUCE.md, sources with fetch dates
  (December 8 and 9, 2026) and the King's Printer licence
  terms, and a limits section covering every item the
  verifier enumerated.
- Unit 7 (pushed, remote HEAD equals local HEAD, GitHub
  page shows the README): PASS. This reverses the
  verifier's FAIL, which recorded the state before the
  push. The judge ran it directly: local HEAD is
  8dd3fb2c4ad4869508be75b5bd407b069d76e77d, and
  `git ls-remote` on
  git@ssh.github.com:richardsondx/lean-alberta-law.git
  returns the same hash for HEAD and refs/heads/main;
  the GitHub page for richardsondx/lean-alberta-law is
  public, shows current commit 8dd3fb2, and renders the
  README.
- Unit 8 (THE HARD GATE): PASS. Every golden case
  passes: `results/golden-check.txt` records 4 of 4, and
  the golden check was also run by the verifier. No
  model-audit finding is open: MODEL-AUDIT-DISPOSITIONS.md
  states every (b) and (c) finding is listed and none is
  left open, with the corrected rules written into
  MODEL.md with finding citations; the two assumptions
  not golden-tested (T2 reprint schedules, T4
  not-in-force material) are covered by the model audit's
  sampling and named open in the README limits, as the
  gate allows. One documentation slip, not a gate
  failure: MODEL.md's closing "Test status" section and
  DRAFT header still describe the pre-generation state
  (one golden case, audit not yet run); the audit, the
  dispositions, the golden files, and the README limits
  in the same repo show the true final state.
- Unit 9 (the four federal lessons ruled per item, no
  count or fault list still labelled provisional): PASS.
  Block attribution T1 to T6, combined labels split
  before comparison (I2), table references classed
  separately (B5, 603 pairs, never in the main classes),
  and section identity (I1) are each ruled on in
  MODEL.md, by the model audit, and in the verifier's
  check 8. The judge's grep finds the word "provisional"
  only in CHARTER.md's own predicate text; no count or
  fault list in the repo carries the label.

Overall ruling: COMPLETE. All nine units of the CHARTER
completion predicate pass, including the hard gate
(unit 8). The verifier's single FAIL (unit 7) was a push
step outstanding at verification time; the judge has
verified the push directly and it now passes.

## Post-push verification and Neon judge addendum, Dec 9, 2026

This section was appended after the close-out, in a
documentation-only remedy commit. No count, fault list, or
generated file changed.

- Close-out commit push verification: the judge's Unit 7
  PASS above verified the content commit 8dd3fb2 against
  the remote. The close-out records commit that followed
  it (1f781f1, "Close-out records: judge's verdict, CHARTER
  unit record, MODEL.md test status") was verified after
  its push by the parent agent: remote HEAD
  1f781f1b676f2fdcb5c4d4cf54c9818a6a693858 was verified
  equal to local HEAD by `git ls-remote` against
  git@ssh.github.com:richardsondx/lean-alberta-law.git at
  push time, on Dec 9, 2026. The final pushed state, not
  only the content commit, is therefore evidenced.
- The Neon judge's ruling: an independent outside judge
  (google/gemini-4-neon on OpenRouter, a different model
  family from the builders, verifier, and judge of this
  repo) reviewed the five record documents and ruled
  CONCUR WITH NOTES. It confirmed the core technical
  record: every headline number agrees across counts.json,
  this file, and the README, and the verifier's clean-room
  recount stands. Its notes were documentation defects,
  remedied in this commit: the README precision prose
  summed five false positives against four (now three
  citations and one definition reference, matching
  results/precision-notes.md); the README's fault-list
  noise sentence extrapolated the overall 96.6 percent
  extraction precision into the fault lists unqualified
  (now rewritten: the rate is overall, and false positives
  concentrate in the fault lists); MODEL.md B6 did not say
  whether `Amendingtext` spans inside in-force instruments
  are scanned or skipped (now clarified from the
  generator's implemented rule: spans flatten into the
  containing block and are scanned as its text; the T4
  exclusion is at instrument level only), the leftover
  "(census)" placeholder wording in T3 and T6 is replaced
  with the settled findings, and the register's default
  rule for block classes it does not name is now written
  as B7; and the CHARTER Unit 1 record's "from 1,380
  fetched documents; 27 exclusions" is corrected to the
  evidenced chain (1,765 catalogue products, 1,382 in
  scope, 1,380 distinct documents in the fetched set, the
  27 exclusions deducted from the 1,382 in-scope products
  and named in results/counts.json). The judge also noted
  that Unit 4's axiom and build evidence rests on the
  build log, four-shard spot re-checks, and text grep
  rather than a full clean rebuild and `#print axioms`;
  that note stands as the accurate statement of the
  evidence. The full verdict is filed outside this repo
  at ~/workspace/neon-judge-ontario-alberta-2026-12-09.md
  in the program workspace.
