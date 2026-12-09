#!/usr/bin/env python3
"""Golden corpus check: the generator must reproduce, exactly,
the hand-written expected structure and references in golden/.

The golden files were written by hand from the raw official
source by agents who are not the generator's author (see
golden/README.md). This check runs the generator's own
production path (tools/generate.py collect) over the cached
documents and diffs each golden case against the record the
generator produces for that instrument. Run it on every
generator change:

    python3 tools/check-golden.py

Exit code 0 means every golden case matches exactly. Any diff
is printed in full; a failing golden case blocks completion
under the CHARTER's hard gate until the generator is fixed or
the golden file is corrected with the reason recorded in
golden/README.md. The full output is also written to
results/golden-check.txt.
"""
import glob
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "generate", os.path.join(ROOT, "tools", "generate.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


def main():
    out = []

    def say(s=""):
        print(s)
        out.append(s)

    groups, excluded, census = gen.collect(ROOT)
    chapters = []
    for g in gen.GROUPS:
        chapters += [r["chapter"] for r in groups[g]]
    chpos = {}
    for pos, c in enumerate(chapters):
        chpos.setdefault(c, pos)
    by_chapter = {}
    for g in gen.GROUPS:
        for rec in groups[g]:
            by_chapter[rec["chapter"]] = rec

    files = sorted(glob.glob(os.path.join(ROOT, "golden", "*.json")))
    if not files:
        say("no golden files found")
        return 1
    failures = 0
    for path in files:
        with open(path) as f:
            case = json.load(f)
        name = os.path.basename(path)
        exp = case["expected"]
        rec = by_chapter.get(case["case"])
        if rec is None:
            say(f"FAIL {name}: instrument {case['case']} not in generator output")
            failures += 1
            continue
        diffs = []
        got_sections = [{"ctx": s["ctx"], "label": s["label"], "subs": s["subs"]}
                        for s in rec["sections"]]
        if got_sections != exp["sections"]:
            diffs.append("sections differ")
        if len(got_sections) != exp["sectionCount"]:
            diffs.append(f"sectionCount: golden {exp['sectionCount']} "
                         f"generator {len(got_sections)}")
        nsubs = sum(len(s["subs"]) for s in rec["sections"])
        if nsubs != exp["subdivisionCount"]:
            diffs.append(f"subdivisionCount: golden {exp['subdivisionCount']} "
                         f"generator {nsubs}")
        if rec["defs"] != exp["defs"]:
            diffs.append(f"defs differ:\n  golden   {exp['defs']}\n"
                         f"  generator {rec['defs']}")
        for kind in ("internalRefs", "externalRefs", "defRefs"):
            got = sorted(tuple(r) for r in rec[kind])
            want = sorted(tuple(r) for r in exp[kind])
            if got != want:
                from collections import Counter
                cg, cw = Counter(got), Counter(want)
                diffs.append(f"{kind} differ:\n  golden only   "
                             f"{[list(x) for x in (cw - cg).elements()]}\n"
                             f"  generator only "
                             f"{[list(x) for x in (cg - cw).elements()]}")
        fi, fe, fd = gen.faults(rec, chpos, len(chapters))
        got_faults = {"internal": sorted(tuple(r) for r in fi),
                      "external": sorted(tuple(r) for r in fe),
                      "defRefs": sorted(tuple(r) for r in fd)}
        for kind in ("internal", "external", "defRefs"):
            want = sorted(tuple(r) for r in exp["faults"][kind])
            if got_faults[kind] != want:
                diffs.append(f"faults.{kind} differ:\n  golden   {want}\n"
                             f"  generator {got_faults[kind]}")
        if diffs:
            failures += 1
            say(f"FAIL {name} ({case['case']}):")
            for d in diffs:
                say("  " + d.replace("\n", "\n  "))
            if "sections differ" in diffs:
                gs = {(s["ctx"], s["label"]): s["subs"] for s in exp["sections"]}
                for s in got_sections:
                    key = (s["ctx"], s["label"])
                    if key not in gs:
                        say(f"  generator-only section {key}: {s['subs']}")
                    elif gs[key] != s["subs"]:
                        say(f"  section {key} subs differ:\n"
                            f"    golden    {gs[key]}\n"
                            f"    generator {s['subs']}")
                for key in gs:
                    if key not in {(s["ctx"], s["label"]) for s in got_sections}:
                        say(f"  golden-only section {key}: {gs[key]}")
        else:
            say(f"PASS {name} ({case['case']}): "
                f"{exp['sectionCount']} sections, "
                f"{exp['subdivisionCount']} subdivisions, "
                f"{len(exp['internalRefs'])} internal, "
                f"{len(exp['externalRefs'])} external, "
                f"{len(exp['defRefs'])} definition references")
    say(f"golden: {len(files) - failures}/{len(files)} cases pass")
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "golden-check.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
