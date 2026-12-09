# Precision sample: judge notes (seed 20261209, 116 rows)

## FALSE rows

- Row 0 (Acts/O02P2, body:70, internal, 60): the citation is "section 60 or 61 of the previous Act". "Previous Act" is a defined term in this Act meaning the Occupational Health and Safety Act, SA 2017 cO-2.1, a different instrument. Every s. 60 mention in s. 70 carries that attribution; there is no bare internal citation to s. 60 in the unit.
- Row 9 (Regs/2020_011, body:14, internal, 1): the only citation is "sections 1, 1.1, 2 and 3 of the Schedule to the Act", i.e. the Schedule to the enabling Act (Film and Television Tax Credit Act), not this Regulation's own schedule. Recorded as an internal reference; it is not one.
- Row 11 (Acts/H07, sch4:7, internal, 14): every s. 14 citation in Schedule 4 s. 7 is "of the «Dental Disciplines Act»" ("section 14(1)(a) of the «Dental Disciplines Act»", "sections 14 to 16 ... of the «Dental Disciplines Act»"). No bare internal citation to s. 14 exists in the unit.
- Row 109 (Regs/2010_105, body:1, defref, goods): the text reads "The definition of "goods" in section 1(1)(e) of the Act is broadened to include ...". The definition's home is the enabling Act (Consumer Protection Act); this Regulation does not define "goods". Under R7 a definition reference whose own words place the definition in another instrument is not a local definition reference.

## False-positive patterns

- Attribution that follows the provision number was not honoured, so a citation belonging to another instrument was recorded as internal: "of the previous Act" where "previous Act" is a defined term for the predecessor Act (row 0); "of the Schedule to the Act", the enabling Act's schedule read as the citing regulation's own schedule (row 9); "of the «Dental Disciplines Act»" in a transitional schedule read as a bare internal citation (row 11).
- A definition reference whose words place the definition in the enabling Act ("in section 1(1)(e) of the Act") recorded as a local definition reference (row 109).

## Rows where the context window was not the producing occurrence

Judged TRUE on the producing occurrence found in the full citing unit in each case.

- Row 3 (Regs/2013_201, body:2, internal, 22): window cuts off mid-sentence; the pair is produced by "sections 5 to 27 of this Regulation" later in the same sentence of s. 2 (range includes 22).
- Row 4 (Regs/2024_213, body:31, internal, 35): window shows s. 31(1); the pair is produced by s. 31(2), "Sections 33 to 39 do not apply" (range includes 35).
- Row 45 (Regs/2011_187, body:13, external, Acts/P40): window shows s. 13(1)(a)-(e); the pair is produced by s. 13(1)(g) and (3), "fees ... prescribed under section 9.1 of the Act" (the Public Lands Act, the enabling Act).
- Row 46 (Acts/H07, sch5:9, external, Dental Disciplines Act): window shows the Part 6 mention in s. 9(2); the numbered section citations are in s. 9(3)(a)-(b), "sections 30 to 40" and "sections 41 to 48 of the «Dental Disciplines Act»".
- Row 47 (Regs/2025_295, body:20, external, Acts/R05p3): window ends mid-clause; the pair is produced in the same clause, s. 20(a)(i), "under section 7 of that Act", the antecedent being the «Real Property Governance Act».
- Row 50 (Acts/C12, body:105.793, external, Acts/F09): window shows the opening of the section; the pair is produced by clause (e), "a report made under section 53 of the «Fatality Inquiries Act»".
- Row 53 (Acts/M01, body:22, external, Acts/t06): window shows s. 22(1); the pair is produced by s. 22(2) (and repeated in (4)), "pursuant to section 58 of the «Traffic Safety Act»".
- Row 58 (Regs/2016_029, body:4, external, Regs/2007_204): window shows s. 4(1); the pair is produced by s. 4(2), "policies established by the Minister under section 22 of the «Permit Regulation» (AR 204/2007)" and "establish policies under that section".
- Row 60 (Regs/1995_204, body:22, external, Regs/2014_154): window shows s. 22(1); the pair is produced by s. 22(2), "complies with section 146 of the «Employment Pension Plans Regulation»" (AR 154/2014).
- Row 61 (Regs/2026_134, body:5, external, Criminal Code (Canada)): window shows s. 5(1); the pair is produced by s. 5(2)(a), "an offence under section 123, 124 or 125 of the «Criminal Code» (Canada)".
- Row 64 (Regs/2020_173, body:12, external, Acts/m13): window shows clause (a); the pair is produced by clause (b), "for the purposes of section 45 of the Act" (the Mental Health Act, the enabling Act).
- Row 69 (Regs/2022_161, sch2:54, external, Regs/2021_191): window shows the opening clauses of s. 54; the pair is produced by clause (l), "as described in section 1.1(1) and (2) of the «Occupational Health and Safety Code» (AR 191/2021)".
- Row 70 (Regs/2024_119, body:12, external, Acts/L09): window is truncated; the pairs are produced by s. 12(a)(iii), "a directive made by the Speaker under section 22.3 of the Act", and s. 12(e), "subject to section 22 of the Act" (the Legislative Assembly Act, the enabling Act).
- Row 71 (Regs/2026_195, body:4, external, Acts/M17): window shows s. 4(1); the pair is produced by s. 4(5), "Section 86(1) of the «Mines and Minerals Act» applies".
- Row 73 (Regs/1996_143, body:76.2, external, Acts/G01): window shows s. 76.2(1)-(2), whose «Business Corporations Act» mentions carry no provision number; the pair is produced by s. 76.2(4), "make a decision under section 92 of the Act" (the Gaming, Liquor and Cannabis Act, the enabling Act).
- Row 74 (Acts/H07, sch13:1, external, Health Disciplines Act): window shows s. 1(2)(a)-(b), bare mentions with no provision number; the pair is produced by s. 1(2)(e), "records and information referred to in section 61 of the «Health Disciplines Act»".
- Row 75 (Regs/2003_317, body:1, external, Acts/M17): window shows s. 1(1)(a); the pair is produced by s. 1(1)(b), "pursuant to section 8(1)(c) of the Act" and "section 24(b) of the Act", "Act" being defined in (a) as the «Mines and Minerals Act».
- Row 90 (Acts/t06, body:64, defref, Director): window shows s. 64(g.1); the pair is produced elsewhere in s. 64 by "the Director, as defined in section 58", the R7 "as defined in section ..." form, "Director" being defined in s. 58(1) of the same Act.

## Judgment calls under the model as written

- Rows 97 and 108 ("resident" in Acts/p15 s. 3 and Acts/O06 s. 10): each Act states, in the section the power serves, ""resident" means resident as defined in the rules" (p15 s. 19(1); O06 s. 91(1)). Under R7's harvest rule as written (a quoted term whose statement continues to "means" is a definition wherever it sits), the term counts as defined in the instrument, so the regulation-power reference to its definition is a local definition reference: TRUE. Noted because the definition's content lives in the rules, not in the Act's own text.
- Row 68 (Regs/2011_068, body:21, external, Acts/M17): the producing citation, "an agreement under section 115 or 116 of the Act", sits in text this section substitutes into the Mines and Minerals Administration Regulation. Read as a citation to that regulation's enabling Act, the Mines and Minerals Act, which is also the citing regulation's enabling Act: TRUE.
- Rows 100 and 115 ("actuarial equivalent" in Acts/M12 sch2:1 and Regs/2001_196 sch2:1): the definitions are "contained in section 1(1) of the principal plan" / "section 1 of the Registered Plan", and each plan is Schedule 1 of the same instrument as the citing Schedule 2. Local under R7's same-instrument scope: TRUE.
- Row 85 (Regs/1989_249, body:1, defref, assets): "section 2(9)" is this Regulation's own s. 2(9); s. 2 is the Regulation's second interpretation section and defines "assets" there. Local: TRUE.
- Row 103 (Regs/1996_272, body:10, defref, Alberta Government funded programs): "as defined in section 13(1)(b)" is s. 13(1)(b) of this same Regulation (Part 3, Interpretation), where the term is defined. Local: TRUE.
