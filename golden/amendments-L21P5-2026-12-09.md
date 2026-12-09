# Amendments to golden/acts-L21P5.json, Dec 9, 2026

Local Government Fiscal Framework Act, SA 2019 c L-21.5. One
correction, verified by hand against the raw official source
(src-data/docs/Acts_L21P5.html, Alberta King's Printer HTML)
before it was applied. No other correction was applied.
tools/generate.py was not edited.

## 1. Internal references: "section N of this Act" inside a schedule targets the body (MODEL.md R3)

Correction: in internalRefs, ['sch1:2', '2'] became
['sch1:2', 'body:2']. No other pair changed, and no count
changed: internalRefs stays at 19 pairs, with no internal
faults.

Authority: MODEL-AUDIT.md Finding 4 (schedule-context
misattributions, the "of this Act" class) and MODEL.md R3 as
amended: a citation "section N of this Act" is an internal
reference to the body context, wherever it is printed,
including inside a schedule or form.

Raw-source evidence: the citing site is Schedule section 2.
The Schedule heading "Schedule - Annual Funding" is printed
after body s. 12, the Schedule restarts numbering at its own
s. 1 ("In this Schedule,"), and its s. 2 is printed under
Part 1, "Municipal Sustainability Initiative Capital
Funding", with the sidenote "Capital funding for fiscal years
before 2024-2025 fiscal year". Schedule s. 2(1) reads:

"2 (1) Subject to subsection (2), where the Minister enters
into a funding agreement under section 2(1) of this Act with
a local government for one or more of the 2021-2022,
2022-2023 and 2023-2024 fiscal years, the local government is
entitled, subject to the terms and conditions of the
agreement, to receive the amount determined by the Minister
to be the local government's share of the available capital
funding for each of those fiscal years."

The citation phrase is "section 2(1) of this Act". The target
is the Act's body section 2, not Schedule section 2: Schedule
s. 2 is about amounts under funding agreements, and the power
to enter into those agreements is body s. 2. The Act's body
does have a section 2, printed under the sidenote "Funding
agreements":

"2 (1) Subject to this Act and the regulations, the Minister
may enter into agreements providing for funding to local
governments."

That confirms the target context is the body, recorded as
"body:2".

Note on the file's handNotes: the original handNotes flagged
this exact ambiguity (the sch1 s. 2(1) citation and the lack,
at the time they were written, of a MODEL.md rule for which
context an "of this Act" citation from inside a schedule
targets). They are preserved verbatim; this amendment records
the resolution of that flagged ambiguity under the rule since
adopted.

## Final counts after the amendment

- sectionCount: 21 (12 body + 9 sch1)
- subdivisionCount: 80
- defs: 13
- internalRefs pairs: 19 (one target respelled, '2' to 'body:2'; faults: 0)
- externalRefs pairs: 12 (faults: 0)
- defRefs pairs: 0 (faults: 0)
