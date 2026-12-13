# The shape of a rule (rules layer)

A rules block is one Python file, `tools/rules_<block>.py`. It holds the
rules as data, checks them against the pinned extract of the Act, and
writes the Lean. The generated Lean is never edited by hand: a
correction goes into the data, and the file is regenerated.

## One rule

```python
rule("bca-6-3", "6(3)", "applicationGate", "corporation",
     "Where the articles or a unanimous shareholder agreement require more votes ...",
     "if the articles or a unanimous shareholder agreement require a greater number of "
     "votes ... prevail",
     overrides=[ov("subjectTo", "6(4)", "Subject to subsection (4)")])
```

| Part | Meaning |
|---|---|
| id | `<act>-<section>-<subsection>`, unique in the block |
| provision | the provision as cited, e.g. `6(3)`; its section must exist in the structural layer |
| kind | what the provision does (definition, duty, power, prohibition, applicationGate, ...) |
| subject | who it speaks to |
| summary | one plain sentence; not checked against the text, so the second reading reads it |
| quote | the Act's words; must be found word for word in the cited section |
| overrides | "subject to", "notwithstanding" and "unless" pointers, each with its own quoted words |

## One variation

A variation records that a document may change a rule, and how:

```python
var("bca-101-1", "usa", "transfer", "Subject to any unanimous shareholder agreement")
```

The source is `articles`, `bylaws`, `usa` or `otherGoverning`. The kind is
`raiseOnly`, `raiseBarred`, `displace`, `transfer` or `enable`. The words
must be found in the rule's section, or in the section of the rule
named as `via` (for example s. 6(3) for every raise).

## What is checked, and by what

| Check | By |
|---|---|
| quotes, override words and variation words appear verbatim | the encoder, against `sources/<chapter>.sections.json`; again by `decide` on the generated Lean |
| the cited section exists | `decide`, against the structural layer's section list |
| override targets and definition links resolve | the encoder and `decide` |
| worked examples give the approved result | `decide`, one theorem per example (`golden/rules/`) |
| general properties | hand-written proofs in `AbLaw/Rules/<Block>Properties.lean` |
| a planted error is caught | `tests/seeded/` |

What is not checked by code: that the summary is a fair reading, that the
kind is right, and that a quote is the operative part of the provision.
Those are for the second reading and the lawyer.

## Adding a block

1. Draft worked examples in `golden/rules/<block>.md`; a lawyer approves them first.
2. `python3 tools/source_text.py extract <chapter> <sections...>` to pin the text.
3. Write `tools/rules_<block>.py`; run it until every quote is found.
4. Write the model and the properties by hand; add the theorems to `tests/Axioms.lean`.
5. Add planted errors to a seeded test; add the block to `docs/rules-blocks.json`.
6. Second reading by someone who did not write the rules.
