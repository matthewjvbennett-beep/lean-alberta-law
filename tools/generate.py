#!/usr/bin/env python3
"""Generator: Alberta King's Printer HTML cache -> Lean shards + results.

Usage:
  python3 tools/generate.py parse   # parse cached HTML, write src-data/cache.json
  python3 tools/generate.py emit    # from cache: write AbLaw/Index.lean, Gen/*.lean, results/*
  python3 tools/generate.py all

Source: the cache written by tools/fetch.py from the official
King's Printer Laws Online catalogue
(https://kings-printer.alberta.ca). The fetched law is NOT vendored
into this repo; see REPRODUCE.md. Per Richardson's locked decision
(Dec 8, 2026), the HTML is parsed directly into the shared internal
record model (parse, cache, emit, the federal/Ontario shape); no
custom XML intermediate is built.

Semantics mirror AbLaw/Basic.lean exactly:
  internalFaults: extracted internal refs whose target (context,
                  label) pair is not the section identity at its
                  claimed position in the same instrument. Section
                  identity is the pair, never the label alone
                  (MODEL.md I1).
  externalFaults: extracted external refs whose target (an index
                  entry, the instrument's page code, when the cited
                  name resolves against the Alberta index, else the
                  name as written) is not at its claimed position.
  defRefFaults:   "definition of ..." refs whose term is not defined
                  in the same instrument.
Duplicate designations are an executable check only (this script);
they are reported in results/, not proved in Lean. Alberta publishes
no parallel French law collection, so there is no divergence check.

How the HTML is read (Microsoft Word export from the King's
Printer; structure lives in paragraph style names, MODEL.md B1-B6):
  Blocks are <p> elements; the class attribute is the Word style.
  Section / Section1 open a section; Subsection, Paragraph,
  Subparagraph, Clause, Clausedef, Subclause, Subsubclause and
  Definition are subdivisions. Citation blocks are amendment
  credits and are skipped (their citations belong to the amending
  instruments). Sidenote blocks are marginal notes, skipped. TOC
  classes are tables of contents, skipped. A heading block whose
  text opens a SCHEDULE or a FORM opens a new context; numbering
  restarts there. Text inside <table> elements carries no section
  structure; its references are extracted as the table class.

How references are extracted (the source tags none of them):
  From the visible text of each section and its subdivisions, with
  italic instrument names wrapped in « » markers. Patterns:
    external: "section N of the <i>Name</i>", the unmarked form
              "section N of the Name Act/Code ...", regulation
              citations by number ("section N of Alberta
              Regulation 272/96", resolved against the index by
              regulation number), "section N of that Act"
    internal: "section N" with no named instrument, "subsection
              N (k)", clause forms, named-schedule forms
    enabling: in a regulation, "section N of the Act" cites the
              enabling Act named in the document's Actname block
    defRef:   "definition of "term""
  The measured precision of this extraction on a hand-judged
  sample is in results/precision.json (tools/precision.py). The
  Lean proofs are exact for the extracted data; the extraction is
  code, not proof, and the README says so.
"""
import argparse, json, os, re, sys
from html.parser import HTMLParser

# ---------------- HTML block extraction ----------------

SECTION_CLASSES = {"Section", "Section1", "SectionXSB", "SectionNu"}
SUB_KINDS = {"Subsection": "ss", "Subsection1": "ss",
             "Paragraph": "p", "Subparagraph": "sp",
             "Clause": "cl", "Clausedef": "cl", "Subclause": "scl",
             "Subsubclause": "sscl", "Subsubparagraph": "sscl",
             "Definition": "def"}
SKIP_CLASSES = {"Citation", "Citation0", "Sidenote", "Sidenote2",
                "SidenoteXSB", "schedname",
                "Title", "Title0", "Chapter", "Chapter0", "Regtitle",
                "Regnumber",
                "Consolidate", "TOCTitle", "TOCContents", "TOCPartTitle",
                "TOCDivisionTitle", "TOCHeading", "TOCSubpartTitle",
                "TOCContentsBold",
                "Enacting", "SectionNumber", "SectionNumbernew0",
                "Headnote", "tablesection", "andoror"}
NOTE_RE = re.compile(r"^«?\s*\(NOTE\b", re.I)
HEADING_CLASSES = {"PartTitle", "DivisionTitle", "SubpartTitle",
                   "Heading", "ScheduleTitle", "FormTitle",
                   "schednumhead", "Schednumhead"}
CREDIT_TOKEN = re.compile(
    r"^(?:(?:(?:RSA|SA)\s+\d{4}\s+)?(?:c[\w.+-]+|\d{4}\s+c[\w.+-]+)"
    r"\s+s[\d.]+[A-Za-z]?|AR\s+\d+/\d+)$")

def is_credit(text):
    """An amendment credit list ("RSA 2000 cW-15 s10;2002 c27
    s7; AR 217/2022"), whatever class the export gave it: every
    semicolon-separated token has the credit shape (MODEL.md
    T1)."""
    toks = [t.strip() for t in text.split(";")]
    return bool(toks) and all(not t or CREDIT_TOKEN.match(t)
                              for t in toks)

class BlockParser(HTMLParser):
    """Flatten King's Printer Word HTML into block records in
    document order. A block is a <p> element: its style class, its
    visible text, italic runs wrapped in « » markers, and whether
    it sits inside a <table>."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.cur = None
        self.table_depth = 0
        self.census = {}

    def _close_block(self):
        text = " ".join("".join(self.cur["text"]).split())
        self.blocks.append({"classes": self.cur["classes"], "text": text,
                            "intable": self.cur["intable"]})
        self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            self.table_depth += 1
        if tag == "p":
            if self.cur is not None:
                self._close_block()
            classes = (a.get("class") or "").split()
            self.cur = {"classes": classes, "text": [],
                        "intable": self.table_depth > 0, "italic": 0}
            for c in classes:
                self.census[c] = self.census.get(c, 0) + 1
            return
        if self.cur is None:
            return
        if tag == "i":
            self.cur["italic"] += 1
            self.cur["text"].append("«")

    def handle_endtag(self, tag):
        if tag == "table" and self.table_depth:
            self.table_depth -= 1
        if self.cur is None:
            return
        if tag == "p":
            self._close_block()
            return
        if tag == "i" and self.cur["italic"]:
            self.cur["italic"] -= 1
            self.cur["text"].append("»")

    def handle_data(self, data):
        if self.cur is not None:
            self.cur["text"].append(data)

# ---------------- label handling ----------------

LABEL_RE = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?(?:\.\d+)*)(?=[\s(])")
RANGE_RE = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?)\s*[-–]\s*(\d+(?:\.\d+)*[A-Z]?)$")
PAIR_RE = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?)\s*(?:,|and)\s*(\d+(?:\.\d+)*[A-Z]?)$")

def _num_parts(s):
    m = re.match(r"^(\d+(?:\.\d+)*)([A-Z]?)$", s)
    if not m:
        return None
    return ([int(x) for x in m.group(1).split(".")], m.group(2))

def expand_label(lab):
    """Split a combined or ranged section label into the individual
    designations it covers (MODEL.md I2), or return None when the
    label is a single designation or a range whose designations
    cannot be enumerated arithmetically."""
    m = RANGE_RE.match(lab) or PAIR_RE.match(lab)
    if not m:
        return None
    a, b = _num_parts(m.group(1)), _num_parts(m.group(2))
    if not a or not b or a[1] != b[1]:
        return None
    (pa, pb) = (a[0], b[0])
    if len(pa) != len(pb) or pa[:-1] != pb[:-1]:
        return None
    lo, hi = pa[-1], pb[-1]
    if hi < lo or hi - lo > 60:
        return None
    out = []
    for n in range(lo, hi + 1):
        parts = pa[:-1] + [n]
        out.append(".".join(str(x) for x in parts) + a[1])
    return out

def canon_label(lab):
    """Canonicalize an unexpandable range label to the hyphen
    spelling (MODEL.md I2)."""
    m = re.match(r"^(\d+(?:\.\d+)*[A-Z]?)\s*(?:[-–]|to)\s*(\d+(?:\.\d+)*[A-Z]?)$", lab)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    return lab

# ---------------- document parsing ----------------

SUB_LABEL = {
    "ss": re.compile(r"^\((\d+(?:\.\d+)*[A-Za-z]*)\)"),
    "p": re.compile(r"^\(([a-zA-Z]+(?:\.[0-9]+)?)\)"),
    "sp": re.compile(r"^\(([ivxIVX]+(?:\.[0-9]+)?|[a-zA-Z]+(?:\.[0-9]+)?)\)"),
    "cl": re.compile(r"^\(([a-z]+(?:\.[0-9]+)?)\)"),
    "scl": re.compile(r"^\(([ivxIVX]+(?:\.[0-9]+)?|[A-Z])\)"),
    "sscl": re.compile(r"^\(([ivxIVX]+|[a-z]+|[A-Z]|\d+(?:\.\d+)*)\)"),
}
MULTI_LABEL = re.compile(r"^\([^)]*\)(?:\s*,\s*\([^)]*\))+(?=\s|$)")
SUB_LABEL_INNER = {"ss": r"\d+(?:\.\d+)*[A-Za-z]*", "p": r"[a-zA-Z]+(?:\.[0-9]+)?",
                   "sp": r"[ivxIVX]+(?:\.[0-9]+)?|[a-zA-Z]+(?:\.[0-9]+)?",
                   "cl": r"[a-z]+(?:\.[0-9]+)?",
                   "scl": r"[ivxIVX]+(?:\.[0-9]+)?|[A-Z]",
                   "sscl": r"[ivxIVX]+|[a-z]+|[A-Z]|\d+(?:\.\d+)*"}

def leading_labels(kind, text):
    """The designations of a subdivision block that carries several
    labels in one paragraph ("(2), (3) Repealed ...", MODEL.md B2):
    each label in the leading comma-separated run is its own
    subdivision. Returns [] when the block does not have that shape:
    every token must be a valid label for the kind, and the text
    after the run must not continue a sentence in lowercase (a
    genuine single-label block whose text opens with a list is not
    split)."""
    m = MULTI_LABEL.match(text)
    if not m:
        return []
    rest = text[m.end():].lstrip()
    if rest and rest[0].islower():
        return []
    labs = []
    for tok in re.findall(r"\(([^)]*)\)", m.group(0)):
        if re.fullmatch(SUB_LABEL_INNER[kind], tok):
            labs.append(f"({tok})")
        else:
            return []
    return labs

DEF_TERM = re.compile(r"^[“\"]([^”\"]{1,120})[”\"]")
QUOTED_TERM = re.compile(r"[“\"]([^”\"]{1,120})[”\"]")
DEF_VERB = re.compile(
    r"(?:\s+has\s+the\s+(?:meaning|same\s+meaning)\b"
    r"|\s+does\s+not\s+(?:include|mean)\b"
    r"|(?:[^“”\".]|“[^”\"]{1,120}”){0,120}?\b(?:means?|includes?)\b)")

def clean_term(t):
    t = t.replace("«", "").replace("»", "")
    return " ".join(t.split()).strip(" ,;")

def own_def_terms(text):
    """The terms a block defines in running text (MODEL.md
    R7): a quoted term whose statement continues to "means"
    or "includes" (a short qualifier may intervene: ""head
    office", in respect of an insurer, means ..."; a second
    quoted term joined by "and" or "or" shares the verb:
    ""shareholder" and "incorporator" include ..."), to "has
    the meaning set out in ...", or to "does not include".
    Section blocks are harvested too: a section that opens
    "2(1) For the purposes of this Act, "adjuster" means ..."
    states its definition in the section's own text. Two
    forms are not definitions of this instrument: a mention
    ("a reference to "this Act" includes ...") and a
    definition stated for another instrument's purposes
    ("For the purposes of the «Other Act», "warranty
    provider" means ...")."""
    out = []
    for m in QUOTED_TERM.finditer(text):
        vm = DEF_VERB.match(text, m.end())
        if not vm:
            continue
        span = vm.group(0)
        if len(span) > 75 or ";" in span or " but " in span:
            # The free-form path to the verb crossed a clause
            # boundary: the quoted words are a mention inside
            # a longer sentence, not the subject of a
            # definition (""group life insured" means a person
            # (the "primary person") whose life ..., but does
            # not include ...").
            continue
        before = text[:m.start()]
        if re.search(r"reference\s+to\s*$", before):
            continue
        if re.search(r"for\s+the\s+purposes\s+of\s+the\s+«",
                     before, re.I):
            continue
        t = clean_term(m.group(1))
        if t and t not in out:
            out.append(t)
    return out

RANGE_BLOCK = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?)\s+to\s+(\d+(?:\.\d+)*[A-Z]?)(?=[\s(]|$)")
COMBINED_BLOCK = re.compile(r"^(\d+(?:\.\d+)*[A-Z]?)\s+and\s+(\d+(?:\.\d+)*[A-Z]?)(?=[\s(]|$)")
SCHED_HEAD = re.compile(r"^SCHEDULE\s+(\S{1,12})\b", re.I)
FORM_HEAD = re.compile(r"^FORM\s+(\d{1,3}[A-Z]?(?:\.\d+)?)\b")

def parse_doc(blocks):
    sections, defs = [], []
    label_only_seen = set()
    ctx, nsched, nform = "body", 0, 0
    schedmap = {}
    cur = None
    pending_text, orphans, orphan_buf = [], [], []
    table_units = []
    enabling = ""
    chapter_line = ""

    def flush_orphan():
        nonlocal orphan_buf
        if orphan_buf:
            orphans.append({"ctx": ctx, "text": " ".join(orphan_buf)})
            orphan_buf = []

    for b in blocks:
        classes = b["classes"]
        base = classes[0] if classes else ""
        text = b["text"]
        if not text:
            # A block with no visible text (a lone &nbsp; at the
            # end of a document, an empty spacer) produces nothing:
            # no subdivision, no continuation, no table unit.
            continue
        if NOTE_RE.match(text):
            # An editorial note block ("(NOTE: ..." or "(Note:
            # ..."), the King's Printer's apparatus, not law: no
            # subdivision, and its text is not scanned for
            # references (MODEL.md T6).
            continue
        if is_credit(text):
            # An amendment credit in a variant or junk class is
            # still a credit: furniture (MODEL.md T1).
            continue
        if b["intable"]:
            if text:
                table_units.append({"site": (f"{cur['ctx']}:{cur['label']}"
                                             if cur else "frontmatter"),
                                    "text": text})
            continue
        if base in ("Actname", "Regname"):
            # The enabling-Act block; in the older regulation
            # series it is classed Regname (MODEL.md A2).
            enabling = text
            continue
        if base == "Chapter":
            chapter_line = text
            continue
        if base in SKIP_CLASSES:
            continue
        if base in HEADING_CLASSES:
            sm = SCHED_HEAD.match(text)
            if not sm and re.match(r"^SCHEDULE\b", text, re.I):
                # A schedule heading with no designation
                # ("Schedule") still opens a schedule context
                # (MODEL.md B3).
                flush_orphan()
                nsched += 1
                ctx = f"sch{nsched}"
                cur = None
                continue
            fm = FORM_HEAD.match(text) if not sm else None
            if sm:
                flush_orphan()
                nsched += 1
                ctx = f"sch{nsched}"
                schedmap[sm.group(1).upper().strip("“”\"'")] = ctx
                cur = None
                continue
            if fm:
                flush_orphan()
                nform += 1
                ctx = f"form{nform}"
                cur = None
                continue
            continue
        if base in SECTION_CLASSES:
            rm = RANGE_BLOCK.match(text) or COMBINED_BLOCK.match(text)
            if rm:
                # A ranged or combined section label ("605 to 607
                # Repealed ...", "13 and 14 Repealed ..."): split
                # into the individual designations (MODEL.md I2).
                # The block's text stays with the first designation;
                # the rest are label-only sections. No carried
                # subsection: what follows the label is the block's
                # text, not a subsection label.
                flush_orphan()
                cur = {"ctx": ctx, "label": rm.group(1), "subs": [],
                       "text": [text]}
                sections.append(cur)
                parts = expand_label(f"{rm.group(1)}-{rm.group(2)}")
                if parts:
                    cur["label"] = parts[0]
                    for extra in parts[1:]:
                        if (ctx, extra) in label_only_seen:
                            continue
                        label_only_seen.add((ctx, extra))
                        sections.append({"ctx": ctx, "label": extra,
                                         "subs": [], "text": []})
                else:
                    cur["label"] = canon_label(
                        f"{rm.group(1)}-{rm.group(2)}")
                for term in own_def_terms(text):
                    if term not in defs:
                        defs.append(term)
                continue
            m = LABEL_RE.match(text)
            if not m:
                # Unlabelled section block: front matter before the
                # first section; a continuation subdivision after.
                if cur is None:
                    if ctx == "body" and not sections:
                        pending_text.append(text)
                    else:
                        orphan_buf.append(text)
                else:
                    cur["subs"].append("cont:")
                    cur["text"].append(text)
                continue
            flush_orphan()
            lab = m.group(1)
            cur = {"ctx": ctx, "label": lab, "subs": [], "text": [text]}
            sections.append(cur)
            parts = expand_label(lab)
            if parts:
                cur["label"] = parts[0]
                for extra in parts[1:]:
                    if (ctx, extra) in label_only_seen:
                        continue
                    label_only_seen.add((ctx, extra))
                    sections.append({"ctx": ctx, "label": extra,
                                     "subs": [], "text": []})
            else:
                cur["label"] = canon_label(lab)
            # A section block that opens with a subsection label
            # ("1 (1) In this Act, ...", or the glued form
            # "1(1) It is hereby ...") carries that subsection.
            rest = text[m.end():].lstrip()
            ssm = re.match(r"^\((\d+(?:\.\d+)*[A-Za-z]*)\)", rest)
            if ssm:
                cur["subs"].append(f"ss:({ssm.group(1)})")
            for term in own_def_terms(text):
                if term not in defs:
                    defs.append(term)
            continue
        kind = SUB_KINDS.get(base)
        if kind is not None:
            if kind != "def":
                for term in own_def_terms(text):
                    if term not in defs:
                        defs.append(term)
            if cur is None:
                if kind == "def":
                    dm = DEF_TERM.match(text)
                    term = clean_term(dm.group(1)) if dm else ""
                    if term and term not in defs:
                        defs.append(term)
                if ctx == "body" and not sections:
                    pending_text.append(text)
                else:
                    orphan_buf.append(text)
                continue
            if kind == "def":
                dm = DEF_TERM.match(text)
                term = clean_term(dm.group(1)) if dm else ""
                cur["subs"].append(f"def:{term}")
                if term:
                    defs.append(term)
            else:
                labs = leading_labels(kind, text)
                if labs:
                    for slab in labs:
                        cur["subs"].append(f"{kind}:{slab}")
                else:
                    lm = SUB_LABEL[kind].match(text)
                    if lm:
                        cur["subs"].append(f"{kind}:({lm.group(1)})")
                    else:
                        # No leading label: a continuation of the
                        # previous subdivision, split off by the
                        # Word export (MODEL.md B2).
                        cur["subs"].append("cont:")
            cur["text"].append(text)
            continue
        # Running text (preamble, headings not otherwise classed,
        # unclassed blocks): belongs to the current section.
        if cur is not None:
            cur["text"].append(text)
        elif ctx == "body" and not sections:
            pending_text.append(text)
        else:
            orphan_buf.append(text)
    flush_orphan()
    for s in sections:
        s["text"] = " ".join(s["text"])
    return {"sections": sections, "defs": defs, "schedmap": schedmap,
            "orphans": orphans, "tableUnits": table_units,
            "frontmatter": " ".join(pending_text),
            "enabling": enabling, "chapterLine": chapter_line,
            "nsched": nsched, "nform": nform}

# ---------------- reference extraction ----------------

NUM = r"(\d+(?:\.\d+)*[A-Za-z]?)"
NUMNC = r"\d+(?:\.\d+)*[A-Za-z]?"
NUMLIST = "(" + NUMNC + r"(?:\s*(?:,|and|or)\s+" + NUMNC + r")*)"

EXT_REGNUM = re.compile(r"(?<![A-Za-z])(?:[Ss]ections?|[Ss]ubsections?)\s+" + NUMLIST + r"(?:\s*\([^)]*\))?\s+of\s+(?:the\s+)?(Alberta\s+Regulation\s+\d+/\d+|AR\s+\d+/\d+)")
INT_CLAUSE = re.compile(r"(?:[Cc]lauses?|[Ss]ubparagraphs?)\s+" + NUM + r"\s*\(")
DEFREF = re.compile(r"[Dd]efinitions?\s+of\s+[“\"]([^”\"]{1,140})[”\"]")
DEFREF_HOME = re.compile(r"of\s+the\s+«[^»]{3,140}»|of\s+the\s+(?:Criminal\s+Code|Income\s+Tax\s+Act|Interpretation\s+Act)")

def split_nums(liststr):
    out = []
    for tok in re.split(r"\s*(?:,|and|or)\s+", liststr):
        tok = tok.strip()
        if tok:
            out.append(tok)
    return out

def expand_range(a, b):
    pa, pb = _num_parts(a), _num_parts(b)
    if not pa or not pb or pa[1] != pb[1]:
        return None
    if len(pa[0]) != len(pb[0]) or pa[0][:-1] != pb[0][:-1]:
        return None
    lo, hi = pa[0][-1], pb[0][-1]
    if hi < lo or hi - lo > 200:
        return None
    return [".".join(str(x) for x in pa[0][:-1] + [n]) + pa[1]
            for n in range(lo, hi + 1)]

def norm_name(s):
    s = s.replace("’", "'").replace(" ", " ")
    s = re.sub(r"\s+", " ", s).strip(" .,;:()")
    return s.lower()

NAME_STOP = {"act", "code", "the", "of", "and", "on", "for"}

def name_variants(nm):
    out = []
    n = norm_name(nm)
    if not n:
        return out
    out.append(("exact", n))
    toks = tuple(sorted(t for t in re.findall(r"[a-z0-9]+", n)
                        if t not in NAME_STOP))
    if toks:
        out.append(("tokens", toks))
    return out

def resolve_name(name_index, raw):
    n = norm_name(raw)
    if n in name_index["exact"]:
        return name_index["exact"][n]
    for kind, key in name_variants(raw):
        if kind == "tokens" and key in name_index["tokens"]:
            return name_index["tokens"][key]
    return None

DESIG = re.compile(r"\d+(?:\.\d+)*[A-Za-z]?")
PIN_RE = re.compile(r"\s*\([^)]*\)")
SEP_RE = re.compile(r"(?:\s*,\s*(?:(?:and|or)\s+)?|\s+(?:and|or)\s+)")
SEC_KW = re.compile(r"(?<![A-Za-z])(?:[Ss]ubsections?|[Ss]ections?)\s+")
LA_MARKED = re.compile(r"\s+of\s+(?:the\s+)?(former\s+)?«([^»]{3,140})»(\s+\(Canada\))?")
LA_ENABLING = re.compile(r"\s+of\s+the\s+Act\b")
LA_ANAPHORIC = re.compile(r"\s+of\s+that\s+Act\b")
LA_SCHED = re.compile(r"\s+of\s+Schedule\s+(\d+(?:\.\d+)*[A-Za-z]?|[A-Z])\b")
LA_SCHED_THIS = re.compile(r"\s+of\s+this\s+Schedule\b")
LA_SCHED_THE = re.compile(r"\s+of\s+the\s+Schedule\b")
LA_THIS_ACT = re.compile(r"\s+of\s+this\s+Act\b")
LA_FEDERAL = re.compile(r"\s+of\s+the\s+federal\s+Act\b")
LA_FORMER = re.compile(r"\s+of\s+the\s+former\s+(Act|Regulation)\b")
LA_FORMER_NESTED = re.compile(
    r"\s+(?:referred\s+to\s+)?in\s+(?:sub)?sections?\s+[\d.]+[A-Za-z]?"
    r"(?:\s*\([^)]*\))?\s+of\s+the\s+former\s+(Act|Regulation)\b")
LA_CODE = re.compile(r"\s+of\s+the\s+Code\b")
LA_ENABLING_APPOS = re.compile(
    r"\s*,\s*or\s+any\s+(?:one\s+or\s+more|part)\s+of\s+those\s+"
    r"provisions\s*,\s*of\s+the\s+Act\b")
LA_LIST_END = re.compile(r"\s+and\s+Schedule\s+[\dA-Z.]+\s+to\s+the\s+"
                         r"(former\s+)?«([^»]{3,140})»")
UNIT_NAMED = re.compile(r"^\s*\d+(?:\.\d+)*[A-Za-z]?(?:\s*\(\d+\))?\s*«([^»]{3,140})»")
LA_PLAIN = re.compile(r"\s+of\s+the\s+([A-Z][A-Za-zÀ-ÿ'’\- ]{2,70}?(?:Act|Code|Charter|Constitution|Convention|Treaty))(?=[\s,.;:)]|$)")
ANTECEDENT = re.compile(r"(former\s+)?«([^»]{3,140})»")
ASDEF = re.compile(r"([A-Z][A-Za-zÀ-ÿ'’\- ]{2,80}?),\s+as\s+defined\s+in\b")

def _numkey(label):
    """Numeric key of a designation: its dotted parts as a
    tuple of numbers, or None when a part is not numeric."""
    out = []
    for part in label.split("."):
        m = re.match(r"^(\d+)", part)
        if not m:
            return None
        out.append(int(m.group(1)))
    return tuple(out)


def seq_expand(seq, a, b):
    """Range expansion over the instrument's own section
    sequence in one context: every label from a to b in
    document order whose numeric value lies between the
    endpoints' values. Used when arithmetic expansion
    cannot apply (a range that crosses a decimal boundary,
    "1 to 15.1"). The numeric filter matters where a
    document's order is not monotonic (an interleaved
    reprint block, as in Regs/2018_039 and Regs/2018_040,
    whose body sequence runs 4, 648, 648.001, ..., 648.2,
    5, ...): "sections 4 to 8" in such a document means
    the sections numbered 4 to 8, not everything printed
    between them (MODEL.md R9)."""
    if a not in seq or b not in seq:
        return None
    ia, ib = seq.index(a), seq.index(b)
    if ia > ib:
        return None
    ka, kb = _numkey(a), _numkey(b)
    if ka is None or kb is None:
        return seq[ia:ib + 1]
    return [x for x in seq[ia:ib + 1]
            if (k := _numkey(x)) is not None and ka <= k <= kb]

def parse_list(s, i, seq):
    """Parse a designation list in s starting at index i (just
    after "section(s)" or "subsection(s)"). One entry per
    designation; subsection pins are consumed and dropped; a
    bare pin group after a separator is a continuation of the
    preceding designation and records nothing; a range expands
    arithmetically, or over the section sequence when the
    endpoints cross a decimal boundary, or to its two
    endpoints when neither applies. Returns (designations,
    end_index); designations is empty when no designation
    stands at i."""
    desigs = []
    first = True
    while True:
        if not first:
            m = SEP_RE.match(s, i)
            if not m:
                break
            i = m.end()
        m = DESIG.match(s, i)
        if m:
            num = m.group(0)
            i = m.end()
            while True:
                pm = PIN_RE.match(s, i)
                if not pm:
                    break
                i = pm.end()
            rm = re.match(r"\s+to\s+", s[i:])
            done = False
            if rm:
                m2 = DESIG.match(s, i + rm.end())
                if m2:
                    b = m2.group(0)
                    nums = seq_expand(seq, num, b) if seq else None
                    if nums is None:
                        nums = expand_range(num, b)
                    if nums is None:
                        nums = [num, b]
                    desigs += nums
                    i = m2.end()
                    while True:
                        pm = PIN_RE.match(s, i)
                        if not pm:
                            break
                        i = pm.end()
                    done = True
            if not done:
                desigs.append(num)
            first = False
            continue
        if not first:
            # a continuation pin chain ("... and (4)(a) or
            # 450.3(1)"): the pins belong to the preceding
            # designation and record nothing themselves
            j = i
            while True:
                pm = PIN_RE.match(s, j)
                if not pm:
                    break
                j = pm.end()
            if j > i:
                i = j
                continue
        break
    return desigs, i

def extract_refs(text, site, is_reg, enabling_target, name_index, schedmap,
                 ctx_labels=None, own_defs=None, federal_target=None):
    """Extract references from one unit of text. Returns
    (internal, external, defRefs) lists of (site, target).

    A citation is read by one scanner pass (MODEL.md R1-R6):
    after "section(s)" or "subsection(s)", a designation list
    is parsed item by item (pins dropped, continuation pin
    groups merged, ranges expanded), and what follows the
    list decides the class: "of the «name»" (a name split
    across two italic spans is one name; a "former" qualifier
    names the former instrument and is never resolved to the
    current one), "of the Act", "of that Act" (antecedent:
    the nearest preceding «name» in the unit), "of Schedule
    N", "of this Schedule", a plain instrument name, or
    nothing (internal). Spans already claimed are masked so
    no citation is counted twice."""
    # A name the Word export split into two italic spans
    # («Sustainable» «Fiscal Planning and Reporting Act») is
    # one name.
    text = re.sub(r"»\s+«", " ", text)
    internal, external, defrefs = [], [], []
    chars = list(text)

    def mask_span(a, b):
        for i in range(a, b):
            chars[i] = " "

    def mask(m):
        mask_span(m.start(), m.end())

    def masked_text():
        return "".join(chars)

    seq = None
    if ctx_labels:
        seq = ctx_labels.get(site_ctx(site)) or ctx_labels.get("body")

    # A unit that opens with a section label and a «name» and
    # then lists provisions is a list of that instrument's
    # provisions (an application schedule: "1 «Environmental
    # Protection and Enhancement Act» (a) sections 1, 2, ..."):
    # its unattributed citations belong to the named
    # instrument (MODEL.md R2).
    unit_named = None
    um = UNIT_NAMED.match(text)
    if um:
        nm = " ".join(um.group(1).split())
        unit_named = resolve_name(name_index, nm) or nm
    # A unit whose text is a township-and-meridian land
    # description uses "section" for the land-survey unit:
    # its unattributed citations are not references
    # (MODEL.md R2).
    low = text.lower()
    land_survey = "township" in low and "meridian" in low

    # external, regulation by number
    for m in EXT_REGNUM.finditer(masked_text()):
        raw = " ".join(m.group(2).split())
        tgt = resolve_name(name_index, raw) or raw
        for n in split_nums(m.group(1)):
            external.append((site, tgt))
        mask(m)
    # the citation scanner
    s = masked_text()
    for m in SEC_KW.finditer(s):
        if m.start() > 0 and s[m.start() - 1] == "§":
            continue
        desigs, endpos = parse_list(s, m.end(), seq)
        if not desigs:
            continue
        rest = s[endpos:]
        claim_end = endpos
        mm = LA_MARKED.match(rest)
        if mm:
            name = " ".join(mm.group(2).split())
            if mm.group(3):
                name += " (Canada)"
            if mm.group(1):
                tgt = "former " + name
            else:
                tgt = resolve_name(name_index, name) or name
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif LA_ENABLING.match(rest):
            mm = LA_ENABLING.match(rest)
            for n in desigs:
                if is_reg:
                    external.append((site, enabling_target or "the Act"))
                else:
                    internal.append((site, n))
            claim_end = endpos + mm.end()
        elif LA_ENABLING_APPOS.match(rest):
            mm = LA_ENABLING_APPOS.match(rest)
            for n in desigs:
                if is_reg:
                    external.append((site, enabling_target or "the Act"))
                else:
                    internal.append((site, n))
            claim_end = endpos + mm.end()
        elif LA_ANAPHORIC.match(rest):
            mm = LA_ANAPHORIC.match(rest)
            tgt = None
            for am in ANTECEDENT.finditer(text[:m.start()]):
                if am.group(1):
                    tgt = "former " + " ".join(am.group(2).split())
                else:
                    nm = " ".join(am.group(2).split())
                    tgt = resolve_name(name_index, nm) or nm
            if tgt is None:
                tgt = (enabling_target or "the Act") if is_reg else "that Act"
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif LA_THIS_ACT.match(rest):
            mm = LA_THIS_ACT.match(rest)
            for n in desigs:
                if site_ctx(site) == "body":
                    internal.append((site, n))
                else:
                    internal.append((site, f"body:{n}"))
            claim_end = endpos + mm.end()
        elif LA_FORMER.match(rest):
            mm = LA_FORMER.match(rest)
            tgt = "the former " + mm.group(1)
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif LA_FORMER_NESTED.match(rest):
            mm = LA_FORMER_NESTED.match(rest)
            tgt = "the former " + mm.group(1)
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif LA_CODE.match(rest):
            mm = LA_CODE.match(rest)
            tgt = None
            for am in ANTECEDENT.finditer(text[:m.start()]):
                nm = " ".join(am.group(2).split())
                if nm.endswith("Code"):
                    tgt = ("former " if am.group(1) else "") + \
                        (resolve_name(name_index, nm) or nm)
            for n in desigs:
                external.append((site, tgt or "the Code"))
            claim_end = endpos + mm.end()
        elif LA_LIST_END.match(rest):
            mm = LA_LIST_END.match(rest)
            name = " ".join(mm.group(2).split())
            if mm.group(1):
                tgt = "former " + name
            else:
                tgt = resolve_name(name_index, name) or name
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif LA_FEDERAL.match(rest):
            mm = LA_FEDERAL.match(rest)
            tgt = federal_target or "the federal Act"
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif LA_SCHED.match(rest):
            mm = LA_SCHED.match(rest)
            ctx = schedmap.get(mm.group(1).upper())
            for n in desigs:
                internal.append((site, f"{ctx}:{n}" if ctx else n))
            claim_end = endpos + mm.end()
        elif LA_SCHED_THIS.match(rest):
            mm = LA_SCHED_THIS.match(rest)
            for n in desigs:
                internal.append((site, n))
            claim_end = endpos + mm.end()
        elif LA_SCHED_THE.match(rest):
            mm = LA_SCHED_THE.match(rest)
            sched_ctxs = sorted(set(schedmap.values()))
            if len(sched_ctxs) == 1:
                for n in desigs:
                    internal.append((site, f"{sched_ctxs[0]}:{n}"))
            else:
                for n in desigs:
                    internal.append((site, n))
            claim_end = endpos + mm.end()
        elif LA_PLAIN.match(rest):
            mm = LA_PLAIN.match(rest)
            name = " ".join(mm.group(1).split())
            tgt = resolve_name(name_index, name) or name
            for n in desigs:
                external.append((site, tgt))
            claim_end = endpos + mm.end()
        elif unit_named is not None:
            for n in desigs:
                external.append((site, unit_named))
        elif land_survey:
            pass
        else:
            for n in desigs:
                internal.append((site, n))
        mask_span(m.start(), claim_end)
        s = masked_text()
    # clause and subparagraph singles ("clause 5(a) of ...")
    for m in INT_CLAUSE.finditer(masked_text()):
        internal.append((site, m.group(1)))
        mask(m)
    # definition references. A definition reference whose own
    # words place the definition in another instrument is not
    # recorded (MODEL.md R7): the home is tested on the words
    # around the reference, before it (the same sentence's
    # lead-in: "In the application of section 89 of the
    # federal Act ..., the definition of "eligible dividend"
    # ...") and after it ("the definition of "consumer" is in
    # section 1(1)(b) of the Act").
    def sentence_start(i):
        seg = text[max(0, i - 160):i]
        j = seg.rfind(". ")
        return i - len(seg) + j + 2 if j >= 0 else max(0, i - 160)

    def sentence_end(i):
        j = i
        while j < min(len(text), i + 320):
            if text[j] == "." and j + 2 < len(text) \
                    and text[j + 1] == " " \
                    and (text[j + 2].isupper() or text[j + 2].isdigit()):
                return j + 1
            j += 1
        return min(len(text), i + 320)

    def home_elsewhere(window):
        if "«" in window:
            return True
        if re.search(r"\bfederal\b", window, re.I):
            return True
        if "Income Tax Act" in window or "Criminal Code" in window:
            return True
        if re.search(r"\bthat Act\b", window):
            return True
        if re.search(r"\bbylaw\b", window, re.I):
            return True
        if "striking out" in window:
            return True
        if "not defined" in window:
            return True
        if is_reg and re.search(r"\b(?:of|in|to|under) the Act\b",
                                 window):
            return True
        return False

    for m in DEFREF.finditer(text):
        if home_elsewhere(text[sentence_start(m.start()):m.start()]):
            continue
        after = text[m.end():sentence_end(m.end())]
        if home_elsewhere(after):
            continue
        term = " ".join(m.group(1).split()).strip(" ,;")
        if not term:
            continue
        # In an instrument that applies the federal Income
        # Tax Act, a definition reference to a term the
        # instrument does not define, placed in a numbered
        # provision with no local marker, is read as the
        # federal Act's provision (MODEL.md R7). The local
        # marker test looks at the words up to the home
        # phrase and just past it: a "this Act" later in
        # the sentence is usually a contrast ("shall be
        # read as a reference to section 18(1.1) of this
        # Act"), not the definition's home.
        if federal_target is not None and own_defs is not None \
                and term not in own_defs:
            hm = re.search(r"\bin\s+(?:sub)?section\s+\d", after)
            if hm:
                span = after[:hm.end() + 14]
                if "this Act" not in span \
                        and "this section" not in span:
                    continue
        defrefs.append((site, term))
    # "TERM, as defined in section ...": a reference to the
    # definition of a term of this same instrument (MODEL.md
    # R7). Recorded only when the phrase is in fact one of
    # the instrument's defined terms, and when what follows
    # "as defined in" is a bare provision reference of this
    # instrument, not another instrument's name.
    if own_defs:
        for m in ASDEF.finditer(text):
            phrase = " ".join(m.group(1).split())
            if phrase not in own_defs:
                continue
            after = text[m.end():m.end() + 150]
            after = re.split(r"[,.]", after, maxsplit=1)[0]
            if "«" in after or re.search(r"\bfederal\b", after, re.I):
                continue
            nm = re.match(r"\s*(?:in\s+|under\s+)?the\s+([A-Z][A-Za-z]+)",
                          after)
            if nm and (nm.group(1) != "Act" or is_reg):
                continue
            if is_reg and re.search(r"\bthe Act\b", after):
                continue
            defrefs.append((site, phrase))
    return internal, external, defrefs


def collect(root):
    cat = json.load(open(os.path.join(root, "src-data", "catalogue.json")))
    ins = [r for r in cat["products"]
           if r["status"] in ("Office Consolidation", "Current") and r["page"]]
    seen, records, excluded = {}, [], []
    for r in ins:
        key = (r["legType"], r["page"])
        if key in seen:
            excluded.append({"chapter": r["chapter"], "title": r["title"],
                               "reason": "duplicate catalogue product for the same document"})
            continue
        seen[key] = r
        records.append(r)
    # Instruments that print only the unproclaimed or
    # not-in-force sections of an amendment Act (page codes
    # ending _unpr) are amendment material, not ordinary
    # Acts: excluded and counted (MODEL.md T4).
    kept = []
    for r in records:
        if r["page"].endswith("_unpr"):
            excluded.append({"chapter": r["chapter"], "title": r["title"],
                             "reason": "unproclaimed/not-in-force sections "
                                       "only (amendment material, MODEL.md T4)"})
        else:
            kept.append(r)
    records = kept
    # name index over all instruments
    name_index = {"exact": {}, "tokens": {}}
    tok_collide = set()
    for r in records:
        code = f"{r['legType']}/{r['page']}"
        for kind, key in name_variants(r["title"]):
            if kind == "exact":
                name_index["exact"].setdefault(key, code)
            else:
                if key in name_index["tokens"] and name_index["tokens"][key] != code:
                    tok_collide.add(key)
                name_index["tokens"].setdefault(key, code)
        if r["legType"] == "Regs":
            m = re.match(r"^(\d+)/(\d{4})$", r["chapter"].strip())
            if m:
                short = f"{m.group(1)}/{m.group(2)[-2:]}"
                for alias in (f"alberta regulation {short}", f"ar {short}"):
                    name_index["exact"].setdefault(alias, code)
    for k in tok_collide:
        del name_index["tokens"][k]
    groups = {"acts": [], "regulations": []}
    census = {}
    for r in records:
        path = os.path.join(root, "src-data", "docs",
                            f"{r['legType']}_{r['page']}.html")
        if not os.path.exists(path):
            excluded.append({"chapter": r["chapter"], "title": r["title"],
                             "reason": "document not fetched (HTTP error or 404 page)"})
            continue
        raw = open(path, "rb").read().decode("cp1252", "replace")
        bp = BlockParser()
        bp.feed(raw)
        for k, v in bp.census.items():
            census[k] = census.get(k, 0) + v
        parsed = parse_doc(bp.blocks)
        is_reg = r["legType"] == "Regs"
        enabling_target = None
        if is_reg and parsed["enabling"]:
            enabling_target = resolve_name(name_index, parsed["enabling"]) \
                or parsed["enabling"]
        ctx_labels = {}
        for s in parsed["sections"]:
            ctx_labels.setdefault(s["ctx"], []).append(s["label"])
        # The two tax Acts apply the federal Income Tax Act:
        # their "of the federal Act" citations name it
        # (MODEL.md R3).
        fed = "Income Tax Act (Canada)" \
            if (r["legType"], r["page"]) in (("Acts", "a15"),
                                             ("Acts", "a30")) else None
        internal, external, defrefs = [], [], []
        units = [(parsed["frontmatter"], "frontmatter")]
        for s in parsed["sections"]:
            units.append((s["text"], f"{s['ctx']}:{s['label']}"))
        for txt, site in units:
            if not txt:
                continue
            i2, e2, d2 = extract_refs(txt, site, is_reg, enabling_target,
                                      name_index, parsed["schedmap"],
                                      ctx_labels, set(parsed["defs"]),
                                      federal_target=fed)
            internal += i2; external += e2; defrefs += d2
        tref = {"internal": [], "external": [], "defRefs": []}
        for u in parsed["tableUnits"]:
            i2, e2, d2 = extract_refs(u["text"], u["site"], is_reg,
                                      enabling_target, name_index,
                                      parsed["schedmap"], ctx_labels,
                                      set(parsed["defs"]),
                                      federal_target=fed)
            tref["internal"] += i2; tref["external"] += e2; tref["defRefs"] += d2
        rec = {"chapter": f"{r['legType']}/{r['page']}",
               "title": r["title"], "chapterField": r["chapter"],
               "currentTo": r.get("currentTo", ""),
               "sections": [{"ctx": s["ctx"], "label": s["label"],
                             "subs": s["subs"]} for s in parsed["sections"]],
               "defs": parsed["defs"], "internalRefs": internal,
               "externalRefs": external, "defRefs": defrefs,
               "tableRefs": tref, "orphans": parsed["orphans"],
               "nsched": parsed["nsched"], "nform": parsed["nform"],
               "enabling": parsed["enabling"]}
        groups["acts" if not is_reg else "regulations"].append(rec)
        print(f"{rec['chapter']}: {len(rec['sections'])} sections", file=sys.stderr)
    return groups, excluded, census

# ---------------- Lean emission (mirrors the federal generator) ----------------

def esc(s):
    return (s.replace("\\", "\\\\").replace('"', '\\"')
             .replace("\n", " ").replace("\r", " "))

def lean_str(s):
    return '"' + esc(s) + '"'

def lean_str_list(xs):
    return "[" + ", ".join(lean_str(x) for x in xs) + "]"

def lean_pairs(xs):
    return "[" + ", ".join(f"({lean_str(a)}, {lean_str(b)})" for a, b in xs) + "]"

CHUNK = 250

def chunked(name, items, render):
    if len(items) <= CHUNK:
        return [], render[0](items)
    lines, names = [], []
    for ci in range(0, len(items), CHUNK):
        nm = f"{name}_{ci // CHUNK}"
        lines.append(f"def {nm} : {render[1]} := {render[0](items[ci:ci + CHUNK])}")
        names.append(nm)
    return lines, " ++ ".join(names)

def lean_triples(xs):
    return "[" + ", ".join("(%s, %s, %d)" % (lean_str(a), lean_str(b), n) for a, b, n in xs) + "]"

ITEM_BUDGET = 2000

def lean_instr(rec, idx, ext_triples, int_triples, defr_triples):
    lines = []
    sec_chunks, cur, cur_items = [], [], 0
    for s in rec["sections"]:
        item = "{ ctx := %s, label := %s, subs := %s }" % (
            lean_str(s["ctx"]), lean_str(s["label"]), lean_str_list(s["subs"]))
        w = 1 + len(s["subs"])
        if cur and cur_items + w > ITEM_BUDGET:
            sec_chunks.append(cur)
            cur, cur_items = [], 0
        cur.append(item)
        cur_items += w
    if cur:
        sec_chunks.append(cur)
    if len(sec_chunks) <= 1:
        sec_expr = "[" + ", ".join(sec_chunks[0] if sec_chunks else []) + "]"
    else:
        names = []
        for ci, ch in enumerate(sec_chunks):
            nm = f"instr_{idx}_sections_{ci}"
            lines.append("def %s : List Section := [%s]" % (nm, ", ".join(ch)))
            names.append(nm)
        sec_expr = " ++ ".join(names)
    trip_type = "List (String × String × Nat)"
    l2, defs_expr = chunked(f"instr_{idx}_defs", rec["defs"],
                            (lambda xs: lean_str_list(xs), "List String"))
    lines += l2
    if not l2:
        defs_expr = lean_str_list(rec["defs"])
    l2, int_expr = chunked(f"instr_{idx}_internalRefs", int_triples,
                           (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        int_expr = lean_triples(int_triples)
    l2, defr_expr = chunked(f"instr_{idx}_defRefs", defr_triples,
                            (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        defr_expr = lean_triples(defr_triples)
    l2, ext_expr = chunked(f"instr_{idx}_externalRefs", ext_triples,
                           (lambda ys: lean_triples(ys), trip_type))
    lines += l2
    if not l2:
        ext_expr = lean_triples(ext_triples)
    lines.append("def instr_%d : Instr := { chapter := %s, title := %s, sections := %s, "
                 "defs := %s, internalRefs := %s, externalRefs := %s, defRefs := %s }"
                 % (idx, lean_str(rec["chapter"]), lean_str(rec["title"]),
                    sec_expr, defs_expr, int_expr, ext_expr, defr_expr))
    return "\n".join(lines)

def site_ctx(site):
    return "body" if site == "frontmatter" else site.split(":", 1)[0]

def target_pair(site, tgt):
    if ":" in tgt:
        c, l = tgt.split(":", 1)
        return (c, l)
    return (site_ctx(site), tgt)

def faults(rec, chpos, nchapters):
    pairs = {(s["ctx"], s["label"]) for s in rec["sections"]}
    internal = [r for r in rec["internalRefs"]
                if target_pair(r[0], r[1]) not in pairs]
    external = [r for r in rec["externalRefs"] if r[1] not in chpos]
    dset = set(rec["defs"])
    defrefs = [r for r in rec["defRefs"] if r[1] not in dset]
    return internal, external, defrefs

def weight(rec):
    nsubs = sum(len(s["subs"]) for s in rec["sections"])
    nrefs = len(rec["internalRefs"]) + len(rec["externalRefs"]) + len(rec["defRefs"])
    return 30 * len(rec["sections"]) + nsubs + 15 * nrefs + 200

GROUPS = ("acts", "regulations")

def emit(cache, outdir, excluded, census):
    groups = cache
    os.makedirs(os.path.join(outdir, "Gen"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "AbLaw"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "results"), exist_ok=True)
    chapters = []
    for g in GROUPS:
        chapters += [r["chapter"] for r in groups[g]]
    with open(os.path.join(outdir, "AbLaw", "Index.lean"), "w") as f:
        f.write("/-! Generated by tools/generate.py from the Alberta\n"
                "    King's Printer instrument index (page codes). Do not edit by hand. -/\n")
        f.write("namespace AbLaw\n\n")
        chunks = [chapters[i:i + 400] for i in range(0, len(chapters), 400)]
        for ci, chunk in enumerate(chunks):
            f.write(f"def chaptersPart{ci} : List String :=\n  {lean_str_list(chunk)}\n\n")
        joined = f"chaptersPart{len(chunks) - 1}" if chunks else "[]"
        for ci in range(len(chunks) - 2, -1, -1):
            joined = f"chaptersPart{ci} ++ ({joined})"
        f.write(f"def chapters : List String :=\n  {joined}\n\n")
        f.write("end AbLaw\n")
    results = {"instruments": {}, "sections": 0, "subdivisions": 0,
               "internalRefs": 0, "externalRefs": 0, "defRefs": 0,
               "tableRefs": {"internal": 0, "external": 0, "defRefs": 0,
                             "total": 0},
               "faults": {"internal": 0, "external": 0, "defRefs": 0,
                          "duplicates": 0,
                          "externalBreakdown": {"notInIndex": 0}},
               "excluded": excluded, "classCensus": census}
    fault_rows = {"internal": [], "external": [], "defRefs": []}
    table_rows, dup_rows = [], []
    gid = 0
    shard_files = []
    chpos = {}
    for pos, c in enumerate(chapters):
        chpos.setdefault(c, pos)
    for gname in GROUPS:
        recs = groups[gname]
        results["instruments"][gname] = len(recs)
        shards, cur, curw = [], [], 0
        for rec in recs:
            w = weight(rec)
            if cur and curw + w > 120000:
                shards.append(cur); cur, curw = [], 0
            cur.append(rec); curw += w
        if cur:
            shards.append(cur)
        for si, shard in enumerate(shards, 1):
            name = f"{gname}-{si:02d}"
            lines = [f"-- Generated shard {name} by tools/generate.py. Do not edit by hand.",
                     "import AbLaw.Basic", "import AbLaw.Index", "",
                     "set_option maxRecDepth 8192", "set_option maxHeartbeats 0", "",
                     "namespace AbLaw.Gen", ""]
            for rec in shard:
                gid += 1
                fi, fe, fd = faults(rec, chpos, len(chapters))
                ext_triples = [(site, tgt, chpos.get(tgt, len(chapters)))
                               for site, tgt in rec["externalRefs"]]
                pairpos = {}
                for pos, s in enumerate(rec["sections"]):
                    pairpos.setdefault((s["ctx"], s["label"]), pos)
                int_triples = [(site, tgt, pairpos.get(target_pair(site, tgt),
                                                       len(rec["sections"])))
                               for site, tgt in rec["internalRefs"]]
                defpos = {}
                for pos, t in enumerate(rec["defs"]):
                    defpos.setdefault(t, pos)
                defr_triples = [(site, term, defpos.get(term, len(rec["defs"])))
                                for site, term in rec["defRefs"]]
                lines.append(lean_instr(rec, gid, ext_triples, int_triples, defr_triples))
                lines.append(f"theorem instr_{gid}_internal : internalFaults instr_{gid} = {lean_pairs(fi)} := by decide")
                lines.append(f"theorem instr_{gid}_external : externalFaults chapters instr_{gid} = {lean_pairs(fe)} := by decide")
                lines.append(f"theorem instr_{gid}_defrefs : defRefFaults instr_{gid} = {lean_pairs(fd)} := by decide")
                lines.append("")
                results["sections"] += len(rec["sections"])
                results["subdivisions"] += sum(len(s["subs"]) for s in rec["sections"])
                results["internalRefs"] += len(rec["internalRefs"])
                results["externalRefs"] += len(rec["externalRefs"])
                results["defRefs"] += len(rec["defRefs"])
                results["faults"]["internal"] += len(fi)
                results["faults"]["external"] += len(fe)
                results["faults"]["defRefs"] += len(fd)
                results["faults"]["externalBreakdown"]["notInIndex"] += len(fe)
                tr = rec.get("tableRefs") or {}
                for kind in ("internal", "external", "defRefs"):
                    rows = tr.get(kind) or []
                    results["tableRefs"][kind] += len(rows)
                    results["tableRefs"]["total"] += len(rows)
                    for site, target in rows:
                        table_rows.append([gname, rec["chapter"], site, kind, target])
                for kind, rows, fl in (("internal", fault_rows["internal"], fi),
                                       ("external", fault_rows["external"], fe),
                                       ("defRefs", fault_rows["defRefs"], fd)):
                    for site, target in fl:
                        rows.append([gname, rec["chapter"], site, target])
                seen, dups = set(), set()
                for s in rec["sections"]:
                    k = (s["ctx"], s["label"])
                    if k in seen and s["label"]:
                        dups.add(k)
                    seen.add(k)
                for ctx, lab in sorted(dups):
                    dup_rows.append([gname, rec["chapter"], f"{ctx}:{lab}"])
                results["faults"]["duplicates"] += len(dups)
            lines.append("end AbLaw.Gen")
            path = os.path.join(outdir, "Gen", name + ".lean")
            with open(path, "w") as f:
                f.write("\n".join(lines) + "\n")
            shard_files.append(path)
    results["shards"] = len(shard_files)
    with open(os.path.join(outdir, "results", "counts.json"), "w") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)
    for kind, rows in fault_rows.items():
        with open(os.path.join(outdir, "results", f"faults-{kind}.csv"), "w") as f:
            f.write("group,chapter,site,target\n")
            for r in rows:
                f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "duplicates.csv"), "w") as f:
        f.write("group,chapter,designation\n")
        for r in dup_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    with open(os.path.join(outdir, "results", "table-refs.csv"), "w") as f:
        f.write("group,chapter,site,kind,target\n")
        for r in table_rows:
            f.write(",".join('"%s"' % x.replace('"', '""') for x in r) + "\n")
    print(json.dumps(results, indent=1, ensure_ascii=False))
    return results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["parse", "emit", "all"])
    ap.add_argument("--out", default=".")
    ap.add_argument("--cache", default="src-data/cache.json")
    a = ap.parse_args()
    root = os.path.dirname(os.path.abspath(__file__)) + "/.."
    cache = None
    if a.mode in ("parse", "all"):
        cache, excluded, census = collect(root)
        with open(os.path.join(root, a.cache), "w") as f:
            json.dump({"groups": cache, "excluded": excluded,
                       "census": census}, f, ensure_ascii=False)
        print(f"cache written: {a.cache}; excluded: {len(excluded)}", file=sys.stderr)
    if a.mode in ("emit", "all"):
        if cache is None:
            with open(os.path.join(root, a.cache)) as f:
                d = json.load(f)
            cache, excluded, census = d["groups"], d["excluded"], d.get("census", {})
        emit(cache, os.path.join(root, a.out) if a.out != "." else root,
             excluded, census)

if __name__ == "__main__":
    main()
