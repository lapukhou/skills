#!/usr/bin/env python3
"""
Coverage gate — prove that EVERY extracted screen was consciously accounted for
when a subset was selected for a downstream artifact (a board, a doc, a deck...).

The trap this guards against: curating by eye collapses screens that *look*
alike but are different ("BUILD AUTOMATION ONE" vs "TWO", a privacy explainer
vs the permission prompt). The extractor already deduped to distinct settled
screens; dropping more of them by gestalt re-introduces the very misses the
extractor fixed. So: account for every manifest row — keep it, or drop it with
a stated reason — and never silently.

Two ways to tell the tool what was used:
  --artifact FILE   grep the artifact for screen filenames (works when the
                    artifact references them by name).
  --used LIST       comma-separated screen numbers or filenames actually used
                    (use this when the artifact embeds images, e.g. base64).

It prints every manifest row NOT covered, with timestamp + duration, so each
must be looked at and consciously kept or dropped.

Usage:
    python3 coverage_check.py <name>_screens/manifest.csv --artifact mockups.html
    python3 coverage_check.py <name>_screens/manifest.csv --used 1,4,5,7,12,22,29
"""
import csv, sys, argparse, pathlib, re


def load_manifest(path):
    return list(csv.DictReader(open(path)))


def covered_from_artifact(rows, artifact_text):
    return {r["n"] for r in rows if r["file"] in artifact_text}


def covered_from_used(rows, used):
    tokens = {t.strip() for t in used.split(",") if t.strip()}
    nums = {t for t in tokens if t.isdigit()}
    files = {t for t in tokens if not t.isdigit()}
    out = set()
    for r in rows:
        n = str(int(r["n"]))
        if n in nums or r["file"] in files or any(f in r["file"] for f in files):
            out.add(r["n"])
    return out


def main():
    p = argparse.ArgumentParser(description="Coverage gate for extracted screens")
    p.add_argument("manifest")
    p.add_argument("--artifact", help="file that references used screen filenames")
    p.add_argument("--used", help="comma-separated screen numbers or filenames used")
    a = p.parse_args()

    rows = load_manifest(a.manifest)
    if a.artifact:
        text = pathlib.Path(a.artifact).read_text(errors="ignore")
        covered = covered_from_artifact(rows, text)
    elif a.used:
        covered = covered_from_used(rows, a.used)
    else:
        sys.exit("Pass --artifact FILE or --used LIST so I know what was actually used.")

    missing = [r for r in rows if r["n"] not in covered]
    total = len(rows)
    print(f"Coverage: {total - len(missing)}/{total} screens accounted for.")
    if not missing:
        print("OK — every extracted screen is in the artifact. Nothing dropped.")
        return
    print(f"\n{len(missing)} NOT in the artifact — decide each (keep, or drop with a reason):\n")
    for r in missing:
        print(f"  #{int(r['n']):02d}  t={float(r['t_sec']):.0f}s  dur={float(r['dur_sec']):.1f}s  {r['file']}")
    print("\nReminder: a screen that merely RESEMBLES one you kept may still be a")
    print("distinct screen (different headline/step/purpose). Judge by content, not")
    print("by how it looks at a glance. Open the ones you're unsure about before dropping.")
    sys.exit(1)


if __name__ == "__main__":
    main()
