#!/usr/bin/env python3
"""Rules block bca-approvals: Business Corporations Act (RSA 2000, c B-9),
what approvals the Act requires and where its rule is only a default.

  python3 tools/rules_bca-approvals.py           # check, then write the Lean and JSON
  python3 tools/rules_bca-approvals.py --check   # check only, write nothing

The rules are data in this file. Before anything is written the tool checks:

  - every `quote`, every override's `words` and every variation's `words` is
    found word for word in the cited section of the pinned extract
    (sources/Acts_B09.sections.json, built by tools/source_text.py);
  - every section label exists in the structural layer's model of the Act
    (instr_52 in Gen/acts-01.lean);
  - every override target that names a provision exists (its section, and its
    subdivisions where the section is in the extract);
  - ids are unique, definition links and variations name encoded rules.

It then writes AbLaw/Rules/BcaApprovals.lean (the rules, the variation table
and kernel-checked facts about the encoding), AbLaw/Rules/BcaApprovalsGolden.lean
(the lawyer's worked examples from golden/rules/bca-approvals.json, each a
theorem the kernel decides) and results/bca-approvals-rules.json.

Pattern after richardsondx/lean-canadian-law tools/rules_csfa-forgiveness-recovery.py
and tools/rules_ita-gst-credit.py. Edit the data here, never the generated Lean.
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CHAPTER = "Acts/B09"
INSTR = "instr_52"
SHARD = os.path.join(ROOT, "Gen", "acts-01.lean")
EXTRACT = os.path.join(ROOT, "sources", "Acts_B09.sections.json")
GOLDEN = os.path.join(ROOT, "golden", "rules", "bca-approvals.json")
OUT_RULES = os.path.join(ROOT, "AbLaw", "Rules", "BcaApprovals.lean")
OUT_GOLDEN = os.path.join(ROOT, "AbLaw", "Rules", "BcaApprovalsGolden.lean")
GOLDEN_DIR = os.path.join(ROOT, "golden", "rules", "bca-approvals-directors.json")
OUT_GOLDEN_DIR = os.path.join(ROOT, "AbLaw", "Rules", "BcaApprovalsDirectorsGolden.lean")
OUT_JSON = os.path.join(ROOT, "results", "bca-approvals-rules.json")

ARTICLES, BYLAWS, USA = "the articles", "the bylaws", "a unanimous shareholder agreement"


def ov(kind, target, words, note=""):
    return {"kind": kind, "target": target, "words": words, "note": note}


def rule(id, provision, kind, actor, statement, quote, conditions=(), overrides=(),
         amounts=(), defLinks=()):
    return {"id": id, "provision": provision,
            "sectionLabel": re.match(r"[0-9.]+", provision).group(0).rstrip("."),
            "kind": kind, "actor": actor, "statement": statement,
            "conditions": list(conditions), "overrides": list(overrides),
            "quote": quote, "amounts": list(amounts), "defLinks": list(defLinks)}


UNLESS_103 = ("Unless the articles or bylaws of, or a unanimous shareholder agreement "
              "relating to, a corporation otherwise provide")

UNLESS_102 = "Unless the articles, bylaws or a unanimous shareholder agreement otherwise provide"
SUBJECT_117 = "Subject to the articles, the bylaws or a unanimous shareholder agreement"
SUBJECT_120 = "This section is subject to any unanimous shareholder agreement"
SUBJECT_121 = "Subject to the articles, the bylaws or any unanimous shareholder agreement"

DATA = [
    # ---- definitions and general rules ----
    rule("bca-1-w", "1(w)", "definition", "shareholders",
         "An ordinary resolution is passed by a majority of the votes cast, or signed by all "
         "the shareholders entitled to vote on it.",
         "passed by a majority of the votes cast by the shareholders who voted in respect of "
         "that resolution, or",
         amounts=[("majority of votes cast, to be exceeded", 1, 2)]),
    rule("bca-1-ii", "1(ii)", "definition", "shareholders",
         "A special resolution is passed by not less than 2/3 of the votes cast, or signed by "
         "all the shareholders entitled to vote on it.",
         "means a resolution passed by a majority of not less than 2/3 of the votes cast by "
         "the shareholders who voted in respect of that resolution or signed by all the "
         "shareholders entitled to vote on that resolution",
         amounts=[("fraction of votes cast, may be met exactly", 2, 3)]),
    rule("bca-1-jj", "1(jj)", "definition", "shareholders",
         "A unanimous shareholder agreement is a written agreement to which all the shareholders "
         "are or are deemed to be parties, or "
         "a written declaration by the beneficial owner of all the issued shares, that provides "
         "for a matter listed in s. 146(1).",
         "a written agreement to which all the shareholders of a corporation are or are deemed "
         "to be parties, whether or not any other person is also a party",
         conditions=["provides for any of the matters enumerated in section 146(1)"]),
    rule("bca-6-2", "6(2)", "permission", "corporation",
         "The articles may contain anything the Act or the law allows the bylaws to contain.",
         "The articles may set out any provision permitted by this Act or by law to be set out "
         "in the bylaws of the corporation."),
    rule("bca-6-3", "6(3)", "applicationGate", "corporation",
         "Where the articles or a unanimous shareholder agreement require more votes of "
         "directors or shareholders than the Act does, the document prevails.",
         "if the articles or a unanimous shareholder agreement require a greater number of "
         "votes of directors or shareholders than that required by the Act to effect any "
         "action, the provisions of the articles or of the unanimous shareholder agreement "
         "prevail",
         overrides=[ov("subjectTo", "6(4)", "Subject to subsection (4)")]),
    rule("bca-6-4", "6(4)", "prohibition", "corporation",
         "The articles may not require more shareholder votes to remove a director than s. 109 "
         "requires.",
         "The articles may not require a greater number of votes of shareholders to remove a "
         "director than the number required by section 109."),
    rule("bca-101-1", "101(1)", "duty", "directors",
         "The directors manage or supervise the management of the business and affairs of the "
         "corporation.",
         "the directors shall manage or supervise the management of the business and affairs "
         "of a corporation",
         overrides=[ov("subjectTo", USA, "Subject to any unanimous shareholder agreement")]),
    rule("bca-103-1", "103(1)", "power", "directors",
         "The directors may borrow, issue debt obligations, give guarantees and grant security "
         "without authorization of the shareholders.",
         "the directors of a corporation may, without authorization of the shareholders,",
         overrides=[ov("subjectTo", ARTICLES, UNLESS_103),
                    ov("subjectTo", BYLAWS, UNLESS_103),
                    ov("subjectTo", USA, UNLESS_103)]),
    rule("bca-106-4", "106(4)", "power", "directors",
         "If the articles so provide, the directors may appoint additional directors between "
         "annual meetings, up to 1/3 of the number who held office at the end of the last "
         "annual meeting.",
         "the directors may, between annual general meetings, appoint one or more additional "
         "directors of the corporation to serve until the next annual general meeting, but the "
         "number of additional directors shall not at any time exceed 1/3 of the number of "
         "directors who held office at the expiration of the last annual meeting of the "
         "corporation",
         overrides=[ov("subjectTo", ARTICLES, "If the articles so provide",
                       "an enabling condition, carried as an edge so its words are checked")],
         amounts=[("cap on additional directors, fraction of directors in office", 1, 3)]),
    rule("bca-109-1", "109(1)", "power", "shareholders",
         "The shareholders may remove a director by ordinary resolution at a special meeting.",
         "the shareholders of a corporation may by ordinary resolution at a special meeting "
         "remove any director or directors from office",
         overrides=[ov("subjectTo", "107(g)",
                       "Subject to section 107(g) or a unanimous shareholder agreement",
                       "cumulative voting; not encoded"),
                    ov("subjectTo", USA,
                       "Subject to section 107(g) or a unanimous shareholder agreement")],
         defLinks=["bca-1-w"]),
    # ---- meetings ----
    rule("bca-138-1", "138(1)", "definition", "shareholders",
         "A quorum is present if the holders of a majority of the shares entitled to vote at "
         "the meeting are present in person or by proxy.",
         "a quorum of shareholders is present at a meeting of shareholders, irrespective of "
         "the number of persons actually present at the meeting, if the holder or holders of a "
         "majority of the shares entitled to vote at the meeting are present in person or "
         "represented by proxy",
         overrides=[ov("subjectTo", BYLAWS, "Unless the bylaws otherwise provide")],
         amounts=[("majority of shares entitled to vote, to be exceeded", 1, 2)]),
    rule("bca-139-1", "139(1)", "definition", "shareholders",
         "Each share carries one vote at a meeting of shareholders.",
         "each share of a corporation entitles the holder of it to one vote at a meeting of "
         "shareholders",
         overrides=[ov("subjectTo", ARTICLES, "Unless the articles otherwise provide")]),
    rule("bca-141-1", "141(1)", "permission", "shareholders",
         "A written resolution signed by all the shareholders entitled to vote on it is as "
         "valid as one passed at a meeting.",
         "A resolution in writing signed by all the shareholders entitled to vote on that "
         "resolution is as valid as if it had been passed at a meeting of shareholders."),
    rule("bca-141-2.1", "141(2.1)", "permission", "shareholders",
         "For a corporation that is not a reporting issuer, a written resolution signed by the "
         "holders of at least 2/3 of the shares entitled to vote is sufficient.",
         "a resolution in writing signed by the holders of at least 2/3 of the shares entitled "
         "to vote on that resolution or at that meeting is sufficient for the purposes of "
         "subsections (1) and (2)",
         conditions=["Where a corporation is not a reporting issuer"],
         amounts=[("fraction of shares entitled to vote, may be met exactly", 2, 3)]),
    # ---- unanimous shareholder agreement ----
    rule("bca-146-1-c", "146(1)(c)", "permission", "shareholders",
         "A unanimous shareholder agreement may restrict or remove the powers of the directors, "
         "in whole or in part.",
         "the management of the business and affairs of the corporation, including the "
         "restriction or abrogation, in whole or in part, of the powers of the directors",
         defLinks=["bca-1-jj"]),
    rule("bca-146-7", "146(7)", "power", "shareholders",
         "To the extent the agreement restricts the directors' powers, the shareholders party "
         "to it have the rights, powers, duties and liabilities of directors, and the directors "
         "are relieved of theirs.",
         "has all the rights, powers and duties and incurs all the liabilities, subject to any "
         "defences available to a director of the corporation, of a director of the corporation "
         "to which the agreement relates to the extent that the agreement restricts the powers "
         "of the directors to manage the business and affairs of the corporation",
         overrides=[ov("deeming", "101(1)",
                       "the directors are thereby relieved of their duties and liabilities",
                       "the directors' management duty moves to the shareholders to that extent")],
         defLinks=["bca-1-jj"]),
    rule("bca-146-8", "146(8)", "prohibition", "shareholders",
         "A unanimous shareholder agreement may be amended only with the written consent of all "
         "those who are shareholders when the amendment takes effect.",
         "A unanimous shareholder agreement may not be amended without the written consent of "
         "all those who are shareholders at the effective date of the amendment.",
         defLinks=["bca-1-jj"]),
    # ---- amendment of articles ----
    rule("bca-173-1", "173(1)", "power", "shareholders",
         "The articles may be amended by special resolution.",
         "the articles of a corporation may by special resolution be amended to",
         overrides=[ov("subjectTo", "176(1)", "Subject to sections 176 and 177",
                       "the words name section 176 as a whole; the edge points at its "
                       "entitlement subsection"),
                    ov("subjectTo", "177", "Subject to sections 176 and 177",
                       "not encoded; s. 177 concerns filing the articles of amendment")],
         defLinks=["bca-1-ii"]),
    rule("bca-173-3", "173(3)", "power", "directors",
         "Where the corporation's name is a designating number, the directors alone may amend "
         "the articles to change it to a verbal name.",
         "where a corporation has a designating number as a name, the directors may amend its "
         "articles to change that name to a verbal name",
         overrides=[ov("notwithstanding", "173(1)", "Notwithstanding subsection (1)"),
                    ov("subjectTo", "12", "subject to section 12", "names; not encoded")]),
    rule("bca-176-1", "176(1)", "permission", "holders of a class or series",
         "The holders of a class, or of a series, vote separately on a proposal to amend the "
         "articles in a way listed in this subsection.",
         "are entitled to vote separately as a class or series on a proposal to amend the "
         "articles to",
         conditions=["the amendment is of a kind listed in clauses (a) to (i)"],
         overrides=[ov("subjectTo", "176(2)", "subject to subsection (2)")]),
    rule("bca-176-2", "176(2)", "applicationGate", "holders of a series",
         "A series votes separately only if the amendment affects it differently from other "
         "shares of the same class.",
         "only if the series is affected by an amendment in a manner different from other "
         "shares of the same class"),
    rule("bca-176-3", "176(3)", "applicationGate", "holders of a class or series",
         "The separate vote applies whether or not the shares otherwise carry the right to vote.",
         "Subsection (1) applies whether or not shares of a class or series otherwise carry the "
         "right to vote."),
    rule("bca-176-4", "176(4)", "definition", "holders of a class or series",
         "An amendment listed in s. 176(1) is adopted when each class or series entitled to "
         "vote separately has approved it by special resolution.",
         "is adopted when the holders of the shares of each class or series entitled to vote "
         "separately on the amendment as a class or series have approved the amendment by a "
         "special resolution",
         defLinks=["bca-1-ii"]),
    # ---- amalgamation ----
    rule("bca-183-3", "183(3)", "permission", "shareholders",
         "Every share of an amalgamating corporation votes on the amalgamation, whether or not "
         "it otherwise carries the right to vote.",
         "Each share of an amalgamating corporation carries the right to vote in respect of an "
         "amalgamation whether or not it otherwise carries the right to vote."),
    rule("bca-183-4", "183(4)", "permission", "holders of a class or series",
         "A class or series votes separately on an amalgamation if the agreement contains a "
         "provision that would give it a separate vote under s. 176 in an amendment.",
         "are entitled to vote separately as a class or series in respect of an amalgamation if "
         "the amalgamation agreement contains a provision that, if contained in a proposed "
         "amendment to the articles, would entitle those holders to vote as a class or series "
         "under section 176",
         overrides=[ov("subjectTo", "176(1)", "under section 176",
                       "a reference that imports the s. 176 test; not an override in terms")]),
    rule("bca-183-5", "183(5)", "definition", "shareholders",
         "An amalgamation agreement is adopted when the shareholders of each amalgamating "
         "corporation have approved it by special resolutions.",
         "an amalgamation agreement is adopted when the shareholders of each amalgamating "
         "corporation have approved of the amalgamation by special resolutions",
         overrides=[ov("subjectTo", "183(4)", "Subject to subsection (4)")],
         defLinks=["bca-1-ii"]),
    rule("bca-184-1", "184(1)", "permission", "directors",
         "A holding corporation and its wholly-owned subsidiaries may amalgamate on resolutions "
         "of the directors of each, without the shareholder approval of s. 183.",
         "may amalgamate and continue as one corporation without complying with sections 182 "
         "and 183 if",
         conditions=["the amalgamation is approved by a resolution of the directors of each "
                     "amalgamating corporation",
                     "the resolutions provide for the matters in clause (b)"],
         overrides=[ov("exception", "183(5)", "without complying with sections 182 and 183",
                       "the words name sections 182 and 183 as wholes")]),
    rule("bca-184-2", "184(2)", "permission", "directors",
         "Two or more wholly-owned subsidiaries of the same holding body corporate may "
         "amalgamate on resolutions of the directors of each, without the shareholder approval "
         "of s. 183.",
         "Two or more wholly\u2011owned subsidiary corporations of the same holding body "
         "corporate may amalgamate and continue as one corporation without complying with "
         "sections 182 and 183 if",
         conditions=["the amalgamation is approved by a resolution of the directors of each "
                     "amalgamating corporation",
                     "the resolutions provide for the matters in clause (b)"],
         overrides=[ov("exception", "183(5)", "without complying with sections 182 and 183",
                       "the words name sections 182 and 183 as wholes")]),
    # ---- continuance ----
    rule("bca-189-3", "189(3)", "permission", "shareholders",
         "Every share votes on a continuance, whether or not it otherwise carries the right to "
         "vote.",
         "Each share of the corporation carries the right to vote in respect of a continuance "
         "whether or not it otherwise carries the right to vote."),
    rule("bca-189-4", "189(4)", "definition", "shareholders",
         "An application for continuance is authorized when the shareholders voting on it have "
         "approved it by special resolution.",
         "An application for continuance becomes authorized when the shareholders voting on it "
         "have approved of the continuance by a special resolution.",
         defLinks=["bca-1-ii"]),
    # ---- sale of property ----
    rule("bca-190-1", "190(1)", "duty", "corporation",
         "A sale, lease or exchange of all or substantially all the property, other than in the "
         "ordinary course of business, requires shareholder approval.",
         "A sale, lease or exchange of all or substantially all the property of a corporation "
         "other than in the ordinary course of business of the corporation requires the "
         "approval of the shareholders in accordance with subsections (2) to (6).",
         conditions=["all or substantially all the property (a judgment supplied as an input)",
                     "other than in the ordinary course of business (a judgment supplied as an "
                     "input)"]),
    rule("bca-190-4", "190(4)", "permission", "shareholders",
         "Every share votes on such a sale, lease or exchange, whether or not it otherwise "
         "carries the right to vote.",
         "Each share of the corporation carries the right to vote in respect of a sale, lease "
         "or exchange referred to in subsection (1) whether or not it otherwise carries the "
         "right to vote."),
    rule("bca-190-5", "190(5)", "applicationGate", "holders of a class or series",
         "A class or series votes separately only if the transaction affects it differently "
         "from another class or series.",
         "only if that class or series is affected by the sale, lease or exchange in a manner "
         "different from the shares of another class or series"),
    rule("bca-190-6", "190(6)", "definition", "shareholders",
         "The sale, lease or exchange is adopted when each class or series entitled to vote on "
         "it has approved it by special resolution.",
         "is adopted when the holders of each class or series entitled to vote on it have "
         "approved of the sale, lease or exchange by a special resolution",
         defLinks=["bca-1-ii"]),
    # ---- dissent ----
    rule("bca-191-1", "191(1)", "permission", "shareholder",
         "A shareholder may dissent from the listed resolutions: certain amendments, an "
         "amalgamation other than under s. 184 or 187, a continuance, and a s. 190 sale.",
         "a holder of shares of any class of a corporation may dissent if the corporation "
         "resolves to",
         overrides=[ov("subjectTo", "192", "Subject to sections 192 and 242", "not encoded"),
                    ov("subjectTo", "242", "Subject to sections 192 and 242", "not encoded"),
                    ov("exception", "184(1)", "otherwise than under section 184 or 187",
                       "short-form amalgamations give no dissent right"),
                    ov("exception", "184(2)", "otherwise than under section 184 or 187",
                       "short-form amalgamations give no dissent right"),
                    ov("exception", "187", "otherwise than under section 184 or 187",
                       "amalgamation with an extra-provincial wholly-owned subsidiary; "
                       "not encoded")]),
    rule("bca-191-2", "191(2)", "permission", "holder of a class or series",
         "A holder of shares of a class or series entitled to vote under s. 176, other than "
         "under s. 176(1)(a), may dissent from the amendment.",
         "A holder of shares of any class or series of shares entitled to vote under section "
         "176, other than section 176(1)(a), may dissent if the corporation resolves to amend "
         "its articles in a manner described in that section.",
         conditions=["s. 192(7) removes the right where the amendment is effected under "
                     "s. 192 (not encoded; the words are in s. 192, not here)"],
         overrides=[ov("exception", "176(1)(a)", "other than section 176(1)(a)")]),
    # ---- wave 2: director level ----
    rule("bca-27.1-1", "27.1(1)", "power", "directors",
         "Where only one class of shares is issued, the directors may authorize a share split "
         "by resolution.",
         "Where the only issued shares of a corporation are of one class, the directors may "
         "authorize the splitting of the shares by resolution."),
    rule("bca-27.1-2", "27.1(2)", "applicationGate", "shareholders",
         "Where more than one class is issued, each class votes separately on a special "
         "resolution to approve a split of any class.",
         "each class of shareholder shall vote separately on a special resolution to approve "
         "the proposed splitting of the shares of any class",
         defLinks=["bca-1-ii"]),
    rule("bca-102-1", "102(1)", "power", "directors",
         "The directors may by resolution make, amend or repeal bylaws.",
         "the directors may, by resolution, make, amend or repeal any bylaws that regulate the "
         "business or affairs of the corporation",
         overrides=[ov("subjectTo", ARTICLES, UNLESS_102),
                    ov("subjectTo", BYLAWS, UNLESS_102),
                    ov("subjectTo", USA, UNLESS_102)]),
    rule("bca-102-2", "102(2)", "duty", "directors",
         "The directors shall submit the bylaw to the shareholders at the next meeting of "
         "shareholders.",
         "The directors shall submit a bylaw, or an amendment or a repeal of a bylaw, made "
         "under subsection (1) to the shareholders at the next meeting of shareholders"),
    rule("bca-102-2-confirm", "102(2)", "power", "shareholders",
         "The shareholders may confirm, reject or amend the bylaw by ordinary resolution.",
         "the shareholders may, by ordinary resolution, confirm, reject or amend the bylaw, "
         "amendment or repeal",
         defLinks=["bca-1-w"]),
    rule("bca-102-3", "102(3)", "applicationGate", "corporation",
         "A bylaw is effective from the date of the directors' resolution until the "
         "shareholders confirm or reject it, and continues if confirmed.",
         "is effective from the date of the resolution of the directors under subsection (1) "
         "until it is confirmed, confirmed as amended or rejected by the shareholders under "
         "subsection (2)"),
    rule("bca-102-4", "102(4)", "applicationGate", "corporation",
         "A bylaw rejected by the shareholders, or not submitted to them, ceases to be "
         "effective, and a later directors' bylaw to substantially the same purpose or effect "
         "is not effective until the shareholders confirm it.",
         "the bylaw, amendment or repeal ceases to be effective and no subsequent resolution "
         "of the directors to make, amend or repeal a bylaw having substantially the same "
         "purpose or effect is effective until it is confirmed or confirmed as amended by the "
         "shareholders"),
    rule("bca-114-2", "114(2)", "definition", "directors",
         "A majority of the number of directors appointed is a quorum at a meeting of "
         "directors, and a quorum may exercise all the powers of the directors despite a "
         "vacancy.",
         "a majority of the number of directors appointed constitutes a quorum at any meeting "
         "of directors, and, notwithstanding any vacancy among the directors, a quorum of "
         "directors may exercise all the powers of the directors",
         overrides=[ov("subjectTo", ARTICLES, "Subject to the articles or bylaws"),
                    ov("subjectTo", BYLAWS, "Subject to the articles or bylaws")],
         amounts=[("majority of the directors appointed, to be exceeded", 1, 2)]),
    rule("bca-114-8", "114(8)", "permission", "directors",
         "A sole director may constitute a meeting.",
         "If a corporation has only one director, that director may constitute a meeting."),
    rule("bca-115-1", "115(1)", "power", "directors",
         "The directors may appoint a managing director or a committee of directors and "
         "delegate to them any of the directors' powers.",
         "delegate to the managing director or committee any of the powers of the directors"),
    rule("bca-115-3", "115(3)", "prohibition", "directors",
         "A managing director or committee has no authority to do the things listed in "
         "s. 115(3).",
         "no managing director and no committee of directors has authority to",
         overrides=[ov("notwithstanding", "115(1)", "Notwithstanding subsection (1)")]),
] + [
    rule("bca-115-3-" + c.replace(".", ""), "115(3)(%s)" % c, "prohibition", "directors",
         "A managing director or committee may not " + s + ".", q)
    for c, s, q in [
        ("a", "submit to the shareholders a matter requiring their approval",
         "submit to the shareholders any question or matter requiring the approval of the "
         "shareholders"),
        ("b", "fill a vacancy among the directors or in the office of auditor",
         "fill a vacancy among the directors or in the office of auditor"),
        ("b.1", "appoint additional directors", "appoint additional directors"),
        ("c", "issue securities except in the manner and on the terms the directors authorized",
         "issue securities except in the manner and on the terms authorized by the directors"),
        ("d", "declare dividends", "declare dividends"),
        ("e", "acquire the corporation's own shares except in the manner and on the terms "
              "the directors authorized",
         "purchase, redeem or otherwise acquire shares issued by the corporation, except in "
         "the manner and on the terms authorized by the directors"),
        ("f", "pay a commission referred to in s. 42",
         "pay a commission referred to in section 42"),
        ("g", "approve a management proxy circular",
         "approve a management proxy circular referred to in Part 12"),
        ("h", "approve financial statements referred to in s. 155",
         "approve any financial statements referred to in section 155"),
        ("i", "adopt, amend or repeal bylaws", "adopt, amend or repeal bylaws"),
    ]
] + [
    rule("bca-117-1", "117(1)", "permission", "directors",
         "A resolution in writing signed by all the directors entitled to vote on it is as "
         "valid as if passed at a meeting.",
         "a resolution in writing, signed by all the directors entitled to vote on that "
         "resolution at a meeting of directors or committee of directors, is as valid as if "
         "it had been passed at a meeting of directors or committee of directors",
         overrides=[ov("subjectTo", ARTICLES, SUBJECT_117),
                    ov("subjectTo", BYLAWS, SUBJECT_117),
                    ov("subjectTo", USA, SUBJECT_117)]),
    rule("bca-120-6", "120(6)", "prohibition", "directors",
         "A director with a disclosable interest in a material contract or transaction shall "
         "not vote on a resolution to approve it, unless an exception applies.",
         "shall not vote on any resolution to approve the contract or transaction unless the "
         "contract or transaction is",
         conditions=["whether the contract and the interest are material is an input"],
         overrides=[ov("subjectTo", USA, SUBJECT_120),
                    ov("deeming", "120(1.1)", "as if that person were a director or officer",
                       "a person acting in the capacity of a director or officer"),
                    ov("exception", "120(6)(a)", "unless the contract or transaction is"),
                    ov("exception", "120(6)(b)", "unless the contract or transaction is"),
                    ov("exception", "120(6)(c)", "unless the contract or transaction is"),
                    ov("exception", "120(6)(d)", "unless the contract or transaction is")]),
    rule("bca-120-6-a", "120(6)(a)", "exemption", "directors",
         "The director may vote where, and only to the extent that, the director undertakes "
         "an obligation for the benefit of the corporation.",
         "a contract or transaction in which, but only to the extent that, the director "
         "undertakes an obligation or obligations for the benefit of the corporation"),
    rule("bca-120-6-b", "120(6)(b)", "exemption", "directors",
         "The director may vote on a contract relating primarily to the director's "
         "remuneration.",
         "a contract or transaction relating primarily to the director’s remuneration as a "
         "director, officer, employee or agent of the corporation or an affiliate"),
    rule("bca-120-6-c", "120(6)(c)", "exemption", "directors",
         "The director may vote on a contract for indemnity or insurance under s. 124.",
         "a contract or transaction for indemnity or insurance under section 124"),
    rule("bca-120-6-d", "120(6)(d)", "exemption", "directors",
         "The director may vote on a contract with an affiliate.",
         "a contract or transaction with an affiliate"),
    rule("bca-120-8", "120(8)", "saving", "corporation",
         "A contract is not void or voidable only because an interested director is present "
         "at, or counted in the quorum of, the meeting that authorized it, if the interest "
         "was disclosed, the contract was approved and it was reasonable and fair.",
         "by reason only that a director with an interest in the contract or transaction is "
         "present at or is counted to determine the presence of a quorum at a meeting of "
         "directors or committee of directors that authorized the contract or transaction",
         conditions=["disclosure, and 'reasonable and fair', are not modelled"]),
    rule("bca-120-8.1", "120(8.1)", "saving", "shareholders",
         "Approval or confirmation by special resolution at a meeting of shareholders, with "
         "disclosure, protects a director or officer acting honestly and in good faith, and a "
         "reasonable and fair contract, even if s. 120(8) is not met.",
         "the material contract or material transaction was approved or confirmed by special "
         "resolution at a meeting of the shareholders",
         conditions=["acting honestly and in good faith, disclosure, and 'reasonable and "
                     "fair', are not modelled"],
         defLinks=["bca-1-ii"]),
    rule("bca-121-a", "121(a)", "power", "directors",
         "The directors may delegate to officers powers to manage the business and affairs, "
         "except powers to do anything referred to in s. 115(3).",
         "except powers to do anything referred to in section 115(3)",
         overrides=[ov("subjectTo", ARTICLES, SUBJECT_121),
                    ov("subjectTo", BYLAWS, SUBJECT_121),
                    ov("subjectTo", USA, SUBJECT_121),
                    ov("exception", "115(3)", "except powers to do anything referred to in section 115(3)")]),
    rule("bca-180-2-a", "180(2)(a)", "power", "directors",
         "The directors may restate the articles by resolution where the restatement only "
         "consolidates previous amendments, or accompanies an amendment the directors may "
         "make without a special resolution.",
         "may be done by a resolution of the directors where the restatement only "
         "consolidates previous amendments or is done in conjunction with an amendment that "
         "the directors are authorized to make without a special resolution"),
    rule("bca-180-2-b", "180(2)(b)", "duty", "shareholders",
         "In all other cases a restatement needs a special resolution.",
         "must be done by special resolution in all other cases",
         defLinks=["bca-1-ii"]),
    rule("bca-187-4", "187(4)", "applicationGate", "directors",
         "An amalgamation with an extra-provincial parent or wholly-owned subsidiary is "
         "adopted, for the Alberta corporation, when its directors approve the agreement.",
         "the agreement is approved by the directors of the corporation",
         conditions=["the other body is authorized to amalgamate by the laws of its "
                     "jurisdiction (s. 187(1)(a))",
                     "the agreement has the terms s. 187(3) requires (not modelled)",
                     "one is the wholly-owned subsidiary of the other (s. 187(1)(b))",
                     "not a professional corporation (s. 187(2))",
                     "the other body's approval is under its own law and is not modelled"]),
    rule("bca-211-1", "211(1)", "power", "directors",
         "A corporation with no issued shares, no property and no liabilities may be "
         "dissolved by resolution of all the directors.",
         "may be dissolved at any time by resolution of all the directors"),
    rule("bca-211-2", "211(2)", "power", "shareholders",
         "A corporation with no property and no liabilities may be dissolved by special "
         "resolution, or by special resolutions of each class if more than one is issued, "
         "whether or not the class otherwise votes.",
         "may be dissolved by special resolution of the shareholders or, if it has issued more "
         "than one class of shares, by special resolutions of the holders of each class "
         "whether or not they are otherwise entitled to vote",
         defLinks=["bca-1-ii"]),
]

# s. 115(3)(c) and (e) are qualified: the edge carries the qualifier's words.
ON_TERMS = "in the manner and on the terms authorized by the directors"
for _r in DATA:
    if _r["id"] in ("bca-115-3-c", "bca-115-3-e"):
        _r["overrides"].append(ov("exception", "the directors' authorization", ON_TERMS))

RAISE_WORDS = "require a greater number of votes of directors or shareholders"
BAR_WORDS = "may not require a greater number of votes of shareholders to remove a director"
AS_BYLAWS = "any provision permitted by this Act or by law to be set out in the bylaws"

# The shareholder votes that s. 6(3) reaches. Removal of a director is listed
# apart because s. 6(4) bars the articles there.
RAISABLE = ["bca-173-1", "bca-176-4", "bca-183-5", "bca-189-4", "bca-190-6"]


def var(ruleId, source, kind, words, viaRule=""):
    return {"ruleId": ruleId, "source": source, "kind": kind, "words": words,
            "viaRule": viaRule}


VARIATIONS = (
    [var(r, s, "raiseOnly", RAISE_WORDS, "bca-6-3") for r in RAISABLE
     for s in ("articles", "usa")]
    + [var("bca-109-1", "usa", "raiseOnly", RAISE_WORDS, "bca-6-3"),
       var("bca-109-1", "articles", "raiseBarred", BAR_WORDS, "bca-6-4"),
       var("bca-109-1", "usa", "displace",
           "Subject to section 107(g) or a unanimous shareholder agreement"),
       var("bca-101-1", "usa", "transfer", "Subject to any unanimous shareholder agreement"),
       var("bca-103-1", "articles", "displace", UNLESS_103),
       var("bca-103-1", "bylaws", "displace", UNLESS_103),
       var("bca-103-1", "usa", "displace", UNLESS_103),
       var("bca-106-4", "articles", "enable", "If the articles so provide"),
       var("bca-138-1", "bylaws", "displace", "Unless the bylaws otherwise provide"),
       var("bca-138-1", "articles", "displace", AS_BYLAWS, "bca-6-2"),
       var("bca-139-1", "articles", "displace", "Unless the articles otherwise provide")]
    # wave 2: director level
    + [var("bca-102-1", s, "displace", UNLESS_102) for s in ("articles", "bylaws", "usa")]
    + [var("bca-114-2", s, "displace", "Subject to the articles or bylaws")
       for s in ("articles", "bylaws")]
    + [var("bca-117-1", s, "displace", SUBJECT_117) for s in ("articles", "bylaws", "usa")]
    + [var("bca-120-6", "usa", "displace", SUBJECT_120)]
    + [var("bca-121-a", s, "displace", SUBJECT_121) for s in ("articles", "bylaws", "usa")]
    # s. 6(3) also reaches the wave 2 votes of shareholders and of directors.
    # s. 211(1) already needs all the directors, so nothing can be raised there.
    + [var(r, s, "raiseOnly", RAISE_WORDS, "bca-6-3")
       for r in ("bca-27.1-2", "bca-102-2-confirm", "bca-180-2-b", "bca-211-2",
                 "bca-27.1-1", "bca-102-1", "bca-180-2-a", "bca-187-4")
       for s in ("articles", "usa")]
)

KINDS = {"duty", "prohibition", "permission", "power", "definition", "penalty",
         "exemption", "applicationGate", "saving"}
OKINDS = {"subjectTo", "notwithstanding", "forGreaterCertainty", "exception", "deeming"}
SOURCES = {"articles", "bylaws", "usa", "otherGoverning"}
VKINDS = {"raiseOnly", "raiseBarred", "displace", "transfer", "enable"}


# ---------------- checks ----------------

def load_sections():
    with open(EXTRACT, encoding="utf-8") as fh:
        ex = json.load(fh)
    return ex, {k: " ".join(p["text"] for p in v) for k, v in ex["sections"].items()}


def structural_labels():
    """Section labels of the Act's body in the structural layer."""
    labels = []
    with open(SHARD, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("def %s_sections_" % INSTR):
                labels += re.findall(r'\{ ctx := "body", label := "([^"]+)"', line)
    if not labels:
        sys.exit("could not read %s section labels from %s" % (INSTR, SHARD))
    return labels


def designators(ex):
    """{section: set of "(x)" designators that open a paragraph} for the extract."""
    out = {}
    for lab, paras in ex["sections"].items():
        ds = set()
        for p in paras:
            m = re.match(r"^(?:[0-9.]+)?(\([^)\s]+\))", p["text"])
            if m:
                ds.add(m.group(1))
        out[lab] = ds
    return out


def target_error(target, labels, desig):
    """An override target that names a provision must exist: its section in the
    structural layer and, where the section is in the extract, each of its
    subdivisions. A target that is a document or other words is not checked."""
    m = re.match(r"^(\d+(?:\.\d+)*)((?:\([^)]+\))*)$", target)
    if not m:
        return None
    sec, rest = m.group(1), re.findall(r"\([^)]+\)", m.group(2))
    if sec not in labels:
        return "no such section"
    if sec in desig:
        for part in rest:
            if part not in desig[sec]:
                return "no subdivision %s in s. %s" % (part, sec)
    return None


def check(data, variations, text, labels, desig):
    errs = []
    ids = [r["id"] for r in data]
    provs = {r["provision"] for r in data}
    by_id = {r["id"]: r for r in data}
    if len(set(ids)) != len(ids):
        errs.append("duplicate rule ids")
    for r in data:
        where = "%s (%s)" % (r["id"], r["provision"])
        if r["kind"] not in KINDS:
            errs.append("%s: unknown kind %s" % (where, r["kind"]))
        if r["sectionLabel"] not in labels:
            errs.append("%s: section %s not in the structural layer" % (where, r["sectionLabel"]))
        sec = text.get(r["sectionLabel"])
        if sec is None:
            errs.append("%s: section %s not in the pinned extract" % (where, r["sectionLabel"]))
            continue
        if not r["quote"] or r["quote"] not in sec:
            errs.append("%s: quote not found word for word: %r" % (where, r["quote"][:70]))
        for c in r["conditions"]:
            pass  # conditions are in our words unless they are quotes; not checked
        for o in r["overrides"]:
            if o["kind"] not in OKINDS:
                errs.append("%s: unknown override kind %s" % (where, o["kind"]))
            if o["words"] not in sec:
                errs.append("%s: override words not found: %r" % (where, o["words"]))
            o["targetEncoded"] = o["target"] in provs
            e = target_error(o["target"], labels, desig)
            if e:
                errs.append("%s: override target %s: %s" % (where, o["target"], e))
        for d in r["defLinks"]:
            if d not in by_id or by_id[d]["kind"] != "definition":
                errs.append("%s: definition link %s is not an encoded definition" % (where, d))
    for v in variations:
        where = "variation %s/%s/%s" % (v["ruleId"], v["source"], v["kind"])
        if v["source"] not in SOURCES or v["kind"] not in VKINDS:
            errs.append("%s: unknown source or kind" % where)
        if v["ruleId"] not in by_id:
            errs.append("%s: no such rule" % where)
            continue
        home = by_id.get(v["viaRule"]) if v["viaRule"] else by_id[v["ruleId"]]
        if home is None:
            errs.append("%s: viaRule %s is not encoded" % (where, v["viaRule"]))
            continue
        if v["words"] not in text.get(home["sectionLabel"], ""):
            errs.append("%s: words not found in s. %s: %r" % (where, home["sectionLabel"], v["words"]))
        if not v["viaRule"] and not any(o["words"] == v["words"] for o in home["overrides"]):
            errs.append("%s: no override edge with these words on the rule" % where)
    return errs


# ---------------- rendering ----------------

def ls(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def llist(xs):
    return "[" + ", ".join(xs) + "]"


def ident(rid):
    return "rule_" + re.sub(r"[^A-Za-z0-9]", "_", rid)


def render_rule(r):
    ovs = ["{ kind := .%s, target := %s, targetEncoded := %s, words := %s, note := %s }" % (
        o["kind"], ls(o["target"]), "true" if o["targetEncoded"] else "false",
        ls(o["words"]), ls(o["note"])) for o in r["overrides"]]
    ams = ["(%s, ⟨%d, %d⟩)" % (ls(n), a, b) for n, a, b in r["amounts"]]
    return "\n".join([
        "def %s : Rule :=" % ident(r["id"]),
        "  { id := %s," % ls(r["id"]),
        "    provision := %s," % ls(r["provision"]),
        "    sectionLabel := %s," % ls(r["sectionLabel"]),
        "    kind := .%s," % r["kind"],
        "    actor := %s," % ls(r["actor"]),
        "    statement := %s," % ls(r["statement"]),
        "    conditions := %s," % llist(ls(c) for c in r["conditions"]),
        "    overrides := %s," % llist(ovs),
        "    quote := %s," % ls(r["quote"]),
        "    amounts := %s," % llist(ams),
        "    defLinks := %s }" % llist(ls(d) for d in r["defLinks"]),
    ])


def chunks(xs, n):
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def render_rules(data, variations, labels, ex):
    out = [
        "-- Generated by tools/rules_bca-approvals.py. Do not edit by hand.",
        "import AbLaw.Rules",
        "import AbLaw.Rules.Constating",
        "",
        "/-!",
        "# Rules block bca-approvals",
        "",
        "Business Corporations Act, RSA 2000, c B-9: what approvals the Act requires",
        "and where its rule is only a default. Quotes are from the Alberta King's",
        "Printer page fetched %s (sha256 %s)," % (ex["fetched"], ex["sha256"][:16]),
        "%s. Each quote was checked word for word against that text" % ex["credit"],
        "before this file was written. This is not the official text.",
        "",
        "The theorems are facts about the encoding, not legal conclusions.",
        "-/",
        "",
        "namespace AbLaw.Rules.BcaApprovals",
        "",
        "open AbLaw.Rules",
        "",
        "set_option maxRecDepth 8192",
        "",
        "/-- Section labels of the Act's body, copied from the structural layer",
        "    (%s in Gen/acts-01.lean). -/" % INSTR,
    ]
    parts = chunks(labels, 60)
    for i, part in enumerate(parts):
        out.append("def sectionLabels%d : List String := %s" % (i, llist(ls(x) for x in part)))
    out.append("def sectionLabels : List String := " +
               " ++ ".join("sectionLabels%d" % i for i in range(len(parts))))
    out.append("")
    for r in data:
        out.append(render_rule(r))
        out.append("")
    out.append("def rules : List Rule := " + llist(ident(r["id"]) for r in data))
    out.append("")
    out.append("def definitionIds : List String := " +
               llist(ls(r["id"]) for r in data if r["kind"] == "definition"))
    out.append("")
    out.append("def variations : List Variation := [")
    out.append(",\n".join(
        "  { ruleId := %s, source := .%s, kind := .%s, words := %s, viaRule := %s }" % (
            ls(v["ruleId"]), v["source"], v["kind"], ls(v["words"]), ls(v["viaRule"]))
        for v in variations))
    out.append("]")
    out.append("")
    out += [
        "theorem ids_unique : idsUnique rules = true := by decide",
        "theorem sections_exist : sectionsExist sectionLabels rules = true := by decide",
        "theorem provisions_match_sections : provisionsMatchSections rules = true := by decide",
        "theorem quotes_present : quotesPresent rules = true := by decide",
        "theorem overrides_resolve : overridesResolve rules = true := by decide",
        "theorem def_links_resolve : defLinksResolve definitionIds rules = true := by decide",
        "theorem variations_backed : variationsBacked rules variations = true := by decide",
        "theorem document_edges_classified :",
        "    documentEdgesClassified rules variations = true := by decide",
        "",
        "end AbLaw.Rules.BcaApprovals",
        "",
    ]
    return "\n".join(out)


def render_golden(cases, src="bca-approvals.json", model="BcaApprovalsEffective",
                  ns="AbLaw.Rules.BcaApprovals.Golden", opens=""):
    out = [
        "-- Generated by tools/rules_bca-approvals.py from golden/rules/%s." % src,
        "-- Do not edit by hand.",
        "import AbLaw.Rules.%s" % model,
        "",
        "/-!",
        "# Worked examples for bca-approvals (%s)" % src,
        "",
        "Each theorem is one of the lawyer's worked examples (golden/rules/*.md): the",
        "facts, and the expected result, which the kernel confirms the encoding",
        "produces.",
        "-/",
        "",
        "namespace %s" % ns,
        "",
        "open AbLaw.Rules AbLaw.Rules.Vote AbLaw.Rules.BcaApprovals" + opens,
        "",
    ]
    for c in cases:
        out.append("/-- Example %s: %s -/" % (c["example"], c["summary"]))
        out.append("theorem %s :\n    %s := by decide" % (c["name"], c["lean"]))
        out.append("")
    out.append("end %s" % ns)
    out.append("")
    return "\n".join(out)


def main(argv):
    ex, text = load_sections()
    labels = structural_labels()
    errs = check(DATA, VARIATIONS, text, labels, designators(ex))
    with open(GOLDEN, encoding="utf-8") as fh:
        cases = json.load(fh)
    with open(GOLDEN_DIR, encoding="utf-8") as fh:
        dcases = json.load(fh)
    names = [c["name"] for c in cases + dcases]
    if len(set(names)) != len(names):
        errs.append("duplicate golden theorem names")
    if errs:
        for e in errs:
            print("FAIL " + e)
        sys.exit(1)
    print("checked %d rules, %d override edges, %d variations, %d worked examples" % (
        len(DATA), sum(len(r["overrides"]) for r in DATA), len(VARIATIONS), len(cases) + len(dcases)))
    if "--check" in argv:
        return
    with open(OUT_RULES, "w", encoding="utf-8") as fh:
        fh.write(render_rules(DATA, VARIATIONS, labels, ex))
    with open(OUT_GOLDEN, "w", encoding="utf-8") as fh:
        fh.write(render_golden(cases))
    with open(OUT_GOLDEN_DIR, "w", encoding="utf-8") as fh:
        fh.write(render_golden(dcases, "bca-approvals-directors.json", "BcaApprovalsDirectors",
                               "AbLaw.Rules.BcaApprovals.Directors.Golden",
                               " AbLaw.Rules.BcaApprovals.Directors"))
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump({"block": "bca-approvals", "chapter": CHAPTER, "source_sha256": ex["sha256"],
                   "fetched": ex["fetched"], "credit": ex["credit"],
                   "rules": DATA, "variations": VARIATIONS}, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote AbLaw/Rules/BcaApprovals.lean, AbLaw/Rules/BcaApprovals*Golden.lean, "
          "results/bca-approvals-rules.json")


if __name__ == "__main__":
    main(sys.argv)
