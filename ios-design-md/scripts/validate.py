#!/usr/bin/env python3
"""
validate.py — sanity-check an iOS-profile DESIGN.md before relying on it.

Catches the two failure classes that bite in practice:
  1. Silent YAML drops — a mapping key with no space after the colon
     (e.g. `bg-raised:{ system: x }`). YAML discards it, the token vanishes,
     nothing errors. We flag any `key:`-without-space inside the front matter.
  2. Structural / profile errors — missing light/dark on a custom color, an
     unknown textStyle, a capsule radius that also sets a value, etc.
     Uses `jsonschema` against assets/ios-profile.schema.json when available;
     otherwise falls back to built-in structural checks.

Exit code 0 = no errors (warnings allowed), 1 = errors found.

Usage:  python3 validate.py path/to/DESIGN.md
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = os.path.join(HERE, "..", "assets", "ios-profile.schema.json")

TEXT_STYLES = {"largeTitle","title","title2","title3","headline","body","callout",
               "subheadline","footnote","caption","caption2"}

findings = []  # (severity, message)
def err(m):  findings.append(("error", m))
def warn(m): findings.append(("warning", m))

def extract_front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        err("no YAML front matter (--- … ---) at top of file")
        return None, None
    return m.group(1), m.start(1)

def check_colon_spacing(raw):
    """Flag `key:value` where the colon isn't followed by a space/newline — the silent-drop bug."""
    for i, line in enumerate(raw.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        # a mapping key at some indent: letters/digits/-/_ then ':' then a non-space, non-EOL char
        m = re.match(r"^(\s*)([A-Za-z0-9_-]+):(?=\S)(.)", line)
        if m and m.group(3) != "/":  # ignore '://' in URLs (rare in front matter)
            err(f"line {i}: '{m.group(2)}:' has no space after the colon — "
                f"YAML will mis-parse or drop this key. Write '{m.group(2)}: …'.")

def structural_checks(ds):
    if not isinstance(ds, dict):
        err("front matter did not parse to a mapping"); return
    if "name" not in ds:
        err("missing required key: name")
    if ds.get("platform") != "ios":
        warn(f"platform is {ds.get('platform')!r}, expected 'ios'")

    for name, c in (ds.get("colors") or {}).items():
        if not isinstance(c, dict):
            err(f"colors.{name}: expected a mapping (system: … or light/dark)"); continue
        if "system" in c:
            continue
        if "light" not in c or "dark" not in c:
            err(f"colors.{name}: custom color must define both 'light' and 'dark'")

    for name, t in (ds.get("typography") or {}).items():
        if not isinstance(t, dict) or "textStyle" not in t:
            err(f"typography.{name}: must set a 'textStyle'"); continue
        if t["textStyle"] not in TEXT_STYLES:
            err(f"typography.{name}: unknown textStyle {t['textStyle']!r}")

    for name, r in (ds.get("radius") or {}).items():
        if not isinstance(r, dict):
            err(f"radius.{name}: expected a mapping"); continue
        style = r.get("style")
        if style in (None, "continuous", "circular") and "value" not in r:
            err(f"radius.{name}: style {style!r} needs a 'value'")
        if style == "capsule" and "value" in r:
            err(f"radius.{name}: capsule is height-driven — remove 'value'")

def schema_check(ds):
    """Run jsonschema if installed; report whether it ran."""
    try:
        import jsonschema
    except ImportError:
        return False
    try:
        schema = json.load(open(SCHEMA, encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(ds)
    except jsonschema.ValidationError as e:
        path = ".".join(str(p) for p in e.absolute_path) or "(root)"
        err(f"schema: {path}: {e.message}")
    except Exception as e:  # noqa: BLE001 — schema/lib issues shouldn't crash the check
        warn(f"schema check skipped ({e})")
    return True

def main():
    if len(sys.argv) != 2:
        sys.exit("usage: validate.py path/to/DESIGN.md")
    path = sys.argv[1]
    text = open(path, encoding="utf-8").read()

    raw, _ = extract_front_matter(text)
    if raw is not None:
        check_colon_spacing(raw)
        try:
            ds = yaml.safe_load(raw) or {}
            structural_checks(ds)
            ran_schema = schema_check(ds)
        except yaml.YAMLError as e:
            err(f"YAML parse error: {e}")
            ran_schema = False

    errors = [m for s, m in findings if s == "error"]
    warns = [m for s, m in findings if s == "warning"]
    for m in errors: print(f"  ✗ error:   {m}")
    for m in warns:  print(f"  ⚠ warning: {m}")

    if 'ran_schema' in dir() and not ran_schema:
        print("  · note: jsonschema not installed — ran built-in structural checks only "
              "(pip install jsonschema for full schema validation)")

    if errors:
        print(f"\n✗ {len(errors)} error(s), {len(warns)} warning(s)")
        sys.exit(1)
    print(f"\n✓ valid ({len(warns)} warning(s))")

if __name__ == "__main__":
    main()
