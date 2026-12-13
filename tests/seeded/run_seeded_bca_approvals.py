#!/usr/bin/env python3
"""Seeded-defect test for the bca-approvals rules block.

Plants known errors, one at a time, in a scratch copy of the repository and
records what catches each: the encoder's own checks (quotes, variations) or
a theorem that no longer checks (a worked example or a property). A defect
that nothing catches is a failure of the test.

  python3 tests/seeded/run_seeded_bca_approvals.py

Works only in a temporary copy; the repository is not modified. Needs `lake`
on PATH (or in ~/.elan/bin).
"""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TOOL = "tools/rules_bca-approvals.py"
VOTE = "AbLaw/Rules/Vote.lean"
EFF = "AbLaw/Rules/BcaApprovalsEffective.lean"
DIR = "AbLaw/Rules/BcaApprovalsDirectors.lean"

# (description, file, text to find exactly once, replacement)
DEFECTS = [
    ("2/3 made 'more than 2/3'", VOTE,
     "def twoThirds : Threshold := ⟨2, 3, false⟩",
     "def twoThirds : Threshold := ⟨2, 3, true⟩"),
    ("majority made 'at least half'", VOTE,
     "def majority : Threshold := ⟨1, 2, true⟩",
     "def majority : Threshold := ⟨1, 2, false⟩"),
    ("abstentions counted as votes cast", VOTE,
     "def Tally.cast (t : Tally) : Nat := t.votesFor + t.votesAgainst",
     "def Tally.cast (t : Tally) : Nat := t.votesFor + t.votesAgainst + t.abstain"),
    ("'every share votes' dropped from s. 183", EFF,
     '| .amalgamationLong => ⟨.shareholders, .special, true, .s176, true, "bca-183-5"⟩',
     '| .amalgamationLong => ⟨.shareholders, .special, false, .s176, true, "bca-183-5"⟩'),
    ("dissent right put on short-form amalgamation", EFF,
     '| .amalgamationShort => ⟨.directors, .board, false, .none, false, "bca-184-1"⟩',
     '| .amalgamationShort => ⟨.directors, .board, false, .none, true, "bca-184-1"⟩'),
    ("class vote dropped from amendments (s. 176)", EFF,
     '| .amendOther => ⟨.shareholders, .special, false, .s176, false, "bca-173-1"⟩',
     '| .amendOther => ⟨.shareholders, .special, false, .none, false, "bca-173-1"⟩'),
    ("special resolution for continuance made ordinary", EFF,
     '| .continuanceOut => ⟨.shareholders, .special, true, .none, true, "bca-189-4"⟩',
     '| .continuanceOut => ⟨.shareholders, .ordinary, true, .none, true, "bca-189-4"⟩'),
    ("2/3 written route allowed for reporting issuers", EFF,
     "(!reportingIssuer && (docThresholds m d).isEmpty && signedByFraction 2 3 s)",
     "((docThresholds m d).isEmpty && signedByFraction 2 3 s)"),
    ("a document threshold replaces the Act's instead of adding to it", EFF,
     "      | some th => th :: docThresholds m d",
     "      | some th => if (docThresholds m d).isEmpty then [th] else docThresholds m d"),
    ("a USA restriction on the directors ignored", EFF,
     'allows variations "bca-101-1" .usa .transfer && d.usaRestricts.contains m',
     "false"),
    ("additional directors allowed without the articles clause", EFF,
     '(allows variations "bca-106-4" .articles .enable && d.articlesAdditionalDirectors)',
     "true"),
    ("cap on additional directors made 1/2", EFF,
     "decide (3 * (alreadyAppointed + additional) ≤ inOffice)",
     "decide (2 * (alreadyAppointed + additional) ≤ inOffice)"),
    ("directors already appointed not counted toward the cap", EFF,
     "decide (3 * (alreadyAppointed + additional) ≤ inOffice)",
     "decide (3 * additional ≤ inOffice)"),
    ("a USA's own removal rule ignored", EFF,
     '(m == .removeDirector && allows variations "bca-109-1" .usa .displace && d.usaRemovalRule) ||',
     "false ||"),
    ("s. 6(4) bar on the articles dropped", TOOL,
     'var("bca-109-1", "articles", "raiseBarred", BAR_WORDS, "bca-6-4")',
     'var("bca-109-1", "articles", "raiseOnly", BAR_WORDS, "bca-6-4")'),
    ("quorum displaced by the articles only, not the bylaws", TOOL,
     'var("bca-138-1", "bylaws", "displace", "Unless the bylaws otherwise provide")',
     'var("bca-138-1", "articles", "displace", "Unless the bylaws otherwise provide")'),
    ("one word changed in a quote", TOOL,
     '"Each share of the corporation carries the right to vote in respect of a continuance "',
     '"Every share of the corporation carries the right to vote in respect of a continuance "'),
    ("variation words that are not in the Act", TOOL,
     'var("bca-139-1", "articles", "displace", "Unless the articles otherwise provide")',
     'var("bca-139-1", "articles", "displace", "Unless the articles provide otherwise")'),
    ("override edge to a provision that is not encoded marked as a rule", TOOL,
     'ov("subjectTo", "6(4)", "Subject to subsection (4)")',
     'ov("subjectTo", "6(5)", "Subject to subsection (4)")'),
    # ---- wave 2: director level ----
    ("directors' quorum made 'at least half'", DIR,
     "decide (appointed + vacancies < 2 * present))",
     "decide (appointed + vacancies ≤ 2 * present))"),
    ("a tie passes a directors' resolution", DIR,
     "decide (v.votesAgainst < v.votesFor))",
     "decide (v.votesAgainst ≤ v.votesFor))"),
    ("a conflicted director's vote counted", DIR,
     "decide (v.votesFor + v.votesAgainst + v.barredPresent ≤ v.present)",
     "decide (v.votesFor + v.votesAgainst ≤ v.present)"),
    ("directors' written resolution allowed by a majority", DIR,
     "decide (0 < entitled) && signed == entitled)",
     "decide (0 < entitled) && decide (entitled < 2 * signed))"),
    ("bylaw not effective until the shareholders confirm", DIR,
     "| .beforeNextMeeting => !barred",
     "| .beforeNextMeeting => false"),
    ("a rejected bylaw stays in effect", DIR,
     "| .voted t => passes majority t))",
     "| .voted _ => true))"),
    ("a bylaw not submitted to the shareholders stays in effect", DIR,
     "     | .notSubmitted => false",
     "     | .notSubmitted => true"),
    ("declaring dividends made delegable", DIR,
     "| .borrow | .other => true",
     "| .borrow | .other | .declareDividends => true"),
    ("'on the terms authorized by the directors' dropped for issuing securities", DIR,
     "| .issueSecurities | .acquireOwnShares => onBoardTerms",
     "| .issueSecurities | .acquireOwnShares => false"),
    ("exceptions to the conflicted-director voting bar dropped", DIR,
     "else some (!interested || exc.isSome)",
     "else some (!interested)"),
    ("a USA's own conflict rule ignored", DIR,
     "if d.usaConflictRule && interested then none",
     "if false then none"),
    ("directors alone split shares with two classes issued", DIR,
     "else if classesIssued == 1 then",
     "else if classesIssued ≤ 2 then"),
    ("every restatement of articles left to the directors", DIR,
     "if boardLevel && !d.usaRestrictsPower && boardResolution then some true",
     "if !d.usaRestrictsPower && boardResolution then some true"),
    ("vacancies ignored in the directors' quorum", DIR,
     "decide (appointed + vacancies < 2 * present))",
     "decide (appointed < 2 * present))"),
    ("sole-director rule (s. 114(8)) dropped", DIR,
     "if appointed == 1 && vacancies == 0 then some (present == 1)",
     "if false then some (present == 1)"),
    ("an officer treated like a committee for issuing securities", DIR,
     "else if who == .officer && (p == .issueSecurities || p == .acquireOwnShares) then none",
     "else if false then none"),
    ("one tally accepted for several classes", DIR,
     "decide (0 < classesIssued) && classVotes.length == classesIssued &&",
     "decide (0 < classesIssued) &&"),
    ("a raised shareholder vote (s. 6(3)) ignored", DIR,
     "if d.shareholderVotesRaised then none else some (passes twoThirds t)",
     "if false then none else some (passes twoThirds t)"),
    ("s. 187(1)(a) authorization by the other jurisdiction ignored", DIR,
     "if !authorizedByForeignLaw || !whollyOwned || professionalCorporation then none",
     "if !whollyOwned || professionalCorporation then none"),
    ("the bylaws allowed to raise a directors' vote under s. 6(3)", TOOL,
     """                 "bca-27.1-1", "bca-102-1", "bca-180-2-a", "bca-187-4")
       for s in ("articles", "usa")]""",
     """                 "bca-27.1-1", "bca-102-1", "bca-180-2-a", "bca-187-4")
       for s in ("articles", "usa", "bylaws")]"""),
    ("dissolution by a majority of the directors", DIR,
     "decide (0 < appointed) && resolved == appointed",
     "decide (0 < appointed) && decide (appointed < 2 * resolved)"),
    ("dissolution by the directors although shares are issued", DIR,
     "!d.usaRestrictsPower && !sharesIssued && !hasProperty",
     "!d.usaRestrictsPower && !hasProperty"),
    ("a delegation limit tied to a clause that is not encoded", DIR,
     '| .declareDividends => some "bca-115-3-d"',
     '| .declareDividends => some "bca-115-3-z"'),
    ("directors' quorum made displaceable by a USA", TOOL,
     'for s in ("articles", "bylaws")]',
     'for s in ("articles", "bylaws", "usa")]'),
    ("one word changed in a director-level quote", TOOL,
     '"may be dissolved at any time by resolution of all the directors"',
     '"may be dissolved at any time by resolution of the directors"'),
]


def env():
    e = dict(os.environ)
    e["PATH"] = os.path.expanduser("~/.elan/bin") + os.pathsep + e.get("PATH", "")
    return e


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, env=env(), capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def failing_theorems(work, output):
    """Names of the theorems at the error positions lake reports."""
    names = []
    for m in re.finditer(r"error: (AbLaw/[^:\s]+\.lean):(\d+):\d+", output):
        path, line = m.group(1), int(m.group(2))
        with open(os.path.join(work, path), encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        for i in range(min(line, len(lines)) - 1, -1, -1):
            t = re.match(r"\s*theorem\s+(\S+)", lines[i])
            if t:
                if t.group(1) not in names:
                    names.append(t.group(1))
                break
    return names


def verdict(work):
    code, out = run([sys.executable, TOOL], work)
    if code != 0:
        first = next((l for l in out.split("\n") if l.startswith("FAIL")), out.strip()[:120])
        return True, "encoder check: " + first[5:105]
    code, out = run(["lake", "build", "AbLaw"], work)
    if code != 0:
        names = failing_theorems(work, out)
        return True, "theorems: " + (", ".join(names[:4]) + (" ..." if len(names) > 4 else "")
                                     if names else "build error")
    return False, "NOT CAUGHT"


def main():
    tmp = tempfile.mkdtemp(prefix="seeded-bca-")
    work = os.path.join(tmp, "repo")
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "src-data", "__pycache__"))
    try:
        caught, why = verdict(work)
        if caught:
            print("control run (no defect) does not pass: " + why)
            return 1
        print("control (no defect): passes\n")
        missed = 0
        for desc, path, old, new in DEFECTS:
            full = os.path.join(work, path)
            with open(full, encoding="utf-8") as fh:
                original = fh.read()
            if original.count(old) != 1:
                print("SETUP ERROR  %s: text to replace found %d times" % (desc, original.count(old)))
                missed += 1
                continue
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(original.replace(old, new))
            caught, why = verdict(work)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(original)
            missed += 0 if caught else 1
            print("%-7s %s\n        %s" % ("caught" if caught else "MISSED", desc, why))
        run([sys.executable, TOOL], work)
        print("\n%d defects planted, %d caught, %d missed" % (
            len(DEFECTS), len(DEFECTS) - missed, missed))
        return 1 if missed else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
