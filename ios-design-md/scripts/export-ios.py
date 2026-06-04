#!/usr/bin/env python3
"""
export-ios.py — DESIGN.md (iOS profile) -> SwiftUI + Asset Catalog.

Reads the YAML front matter of an iOS-profile DESIGN.md and emits:
  <out>/Assets.xcassets/        Color Sets for custom colors (light/dark/HC) + AccentColor
  <out>/DesignSystem.swift      Color/Font/Spacing/Radius/Materials/Motion/Haptics

Custom colors (light/dark) -> .colorset (OS resolves appearance at runtime).
System colors ({system: ...}) -> skipped in xcassets, mapped to Color(uiColor:).
Hex bytes are read as 0-1 components in the token's colorSpace (default display-p3).

Usage:
    python3 export-ios.py path/to/DESIGN.md --out build [--accent-name AccentColor]
"""
import argparse, json, os, re, sys
import yaml

# ---------- front matter ----------

def read_front_matter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        sys.exit("error: no YAML front matter (--- ... ---) at top of file")
    return yaml.safe_load(m.group(1)) or {}

# ---------- helpers ----------

def camel(name):
    parts = re.split(r"[-_]", name)
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])

def cg(value):
    """'16pt' -> '16', '0.5pt' -> '0.5'."""
    s = str(value).strip()
    if s.endswith("pt"):
        s = s[:-2]
    f = float(s)
    return str(int(f)) if f == int(f) else str(f)

def hex_to_components(hexstr):
    h = hexstr.lstrip("#")
    if len(h) == 8:
        r, g, b, a = (int(h[i:i+2], 16) for i in (0, 2, 4, 6))
    elif len(h) == 6:
        r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
        a = 255
    else:
        sys.exit(f"error: bad hex color {hexstr!r}")
    fmt = lambda v: f"{v/255:.3f}"
    return {"red": fmt(r), "green": fmt(g), "blue": fmt(b), "alpha": f"{a/255:.3f}"}

def is_system_color(c):
    return isinstance(c, dict) and "system" in c

def is_custom_color(c):
    return isinstance(c, dict) and "light" in c and "dark" in c

# ---------- xcassets ----------

def colorset_contents(color):
    space = color.get("colorSpace", "display-p3")
    space_key = "display-p3" if space == "display-p3" else "srgb"

    def entry(hexstr, appearances=None):
        e = {"idiom": "universal"}
        if appearances:
            e["appearances"] = appearances
        e["color"] = {"color-space": space_key, "components": hex_to_components(hexstr)}
        return e

    colors = [entry(color["light"])]                                              # Any / Light
    colors.append(entry(color["dark"], [{"appearance": "luminosity", "value": "dark"}]))
    if "lightHC" in color:
        colors.append(entry(color["lightHC"], [{"appearance": "contrast", "value": "high"}]))
    if "darkHC" in color:
        colors.append(entry(color["darkHC"], [
            {"appearance": "luminosity", "value": "dark"},
            {"appearance": "contrast", "value": "high"},
        ]))
    return {"colors": colors, "info": {"author": "design-md", "version": 1}}

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")

def write_colorsets(ds, catalog_dir, accent_name, write_root_contents=True):
    """Write *.colorset dirs into catalog_dir (an .xcassets). When write_root_contents is
    False (integrate-into-existing-catalog mode), the catalog's own Contents.json and any
    AppIcon / other assets are left untouched — only colorsets are added/overwritten.
    Returns (custom, skipped, overwritten)."""
    if write_root_contents:
        write_json(os.path.join(catalog_dir, "Contents.json"),
                   {"info": {"author": "design-md", "version": 1}})

    colors = ds.get("colors", {})
    custom, skipped, overwritten = [], [], []

    def emit(name, color):
        cs_dir = os.path.join(catalog_dir, f"{name}.colorset")
        if os.path.isdir(cs_dir):
            overwritten.append(name)
        write_json(os.path.join(cs_dir, "Contents.json"), colorset_contents(color))
        custom.append(name)

    for name, c in colors.items():
        if is_custom_color(c):
            emit(name, c)
        elif is_system_color(c):
            skipped.append(name)

    # AccentColor from tintColor (resolve {colors.x})
    tint = ds.get("tintColor")
    if isinstance(tint, str):
        m = re.match(r"^\{colors\.([A-Za-z0-9-]+)\}$", tint)
        if m and is_custom_color(colors.get(m.group(1), {})):
            emit(accent_name, colors[m.group(1)])

    return custom, skipped, overwritten

# ---------- DesignSystem.swift ----------

WEIGHTS = {"ultraLight", "thin", "light", "regular", "medium", "semibold", "bold", "heavy", "black"}
STANDARD_MATERIALS = {"ultraThin": ".ultraThin", "thin": ".thin", "regular": ".regular", "thick": ".thick"}

def font_expr(t):
    style = t["textStyle"]
    design = t.get("design", "default")
    base = f"Font.system(.{style}, design: .{design})" if design != "default" else f"Font.system(.{style})"
    if t.get("weight") in WEIGHTS:
        base += f".weight(.{t['weight']})"
    for feat in t.get("features", []):
        if feat == "monospacedDigit":
            base += ".monospacedDigit()"
    return base

def radius_expr(r):
    style = r.get("style", "continuous")
    if style == "capsule":
        return "Capsule()"
    if style == "circular":
        return f"RoundedRectangle(cornerRadius: {cg(r['value'])})"
    return f"RoundedRectangle(cornerRadius: {cg(r['value'])}, style: .continuous)"

def motion_expr(m):
    if "spring" in m:
        s = m["spring"]
        return f"Animation.spring(response: {s['response']}, dampingFraction: {s['dampingFraction']})"
    return f"Animation.{m['type']}(duration: {m['duration']})"

HAPTIC_BODY = {
    "impactLight": "UIImpactFeedbackGenerator(style: .light).impactOccurred()",
    "impactMedium": "UIImpactFeedbackGenerator(style: .medium).impactOccurred()",
    "impactHeavy": "UIImpactFeedbackGenerator(style: .heavy).impactOccurred()",
    "impactSoft": "UIImpactFeedbackGenerator(style: .soft).impactOccurred()",
    "impactRigid": "UIImpactFeedbackGenerator(style: .rigid).impactOccurred()",
    "notificationSuccess": "UINotificationFeedbackGenerator().notificationOccurred(.success)",
    "notificationWarning": "UINotificationFeedbackGenerator().notificationOccurred(.warning)",
    "notificationError": "UINotificationFeedbackGenerator().notificationOccurred(.error)",
    "selection": "UISelectionFeedbackGenerator().selectionChanged()",
}

def build_swift(ds, custom_names):
    L = []
    L.append("// Generated by export-ios.py from DESIGN.md — do not edit by hand.")
    L.append(f"// Design system: {ds.get('name', 'Untitled')}")
    L.append("import SwiftUI")
    L.append("import UIKit")
    L.append("")
    L.append("enum DS {")

    # Colors
    L.append("")
    L.append("    enum Colors {")
    for name, c in ds.get("colors", {}).items():
        prop = camel(name)
        if is_custom_color(c):
            L.append(f'        static let {prop} = Color("{name}")')
        elif is_system_color(c):
            L.append(f"        static let {prop} = Color(uiColor: .{c['system']})")
    L.append("    }")

    # Typography
    if ds.get("typography"):
        L.append("")
        L.append("    enum Typography {")
        for name, t in ds["typography"].items():
            L.append(f"        static let {camel(name)} = {font_expr(t)}")
        L.append("    }")

    # Spacing
    if ds.get("spacing"):
        L.append("")
        L.append("    enum Spacing {")
        for name, v in ds["spacing"].items():
            val = cg(v) if isinstance(v, str) else str(v)
            L.append(f"        static let {camel(name)}: CGFloat = {val}")
        L.append("    }")

    # Radius (shapes are functions-as-properties returning a Shape-ish; use computed for capsule)
    if ds.get("radius"):
        L.append("")
        L.append("    enum Radius {")
        for name, r in ds["radius"].items():
            L.append(f"        static var {camel(name)}: some Shape {{ {radius_expr(r)} }}")
        L.append("    }")

    # Materials
    if ds.get("materials"):
        L.append("")
        L.append("    enum Materials {")
        for name, mat in ds["materials"].items():
            if mat in STANDARD_MATERIALS:
                L.append(f"        static let {camel(name)}: Material = {STANDARD_MATERIALS[mat]}")
            else:
                variant = "clear" if mat == "glass-clear" else "regular"
                L.append(f"        // {camel(name)}: Liquid Glass — apply at call site: .glassEffect(.{variant}, in: …)")
        L.append("    }")

    # Motion
    if ds.get("motion"):
        L.append("")
        L.append("    enum Motion {")
        for name, m in ds["motion"].items():
            key = camel(name)
            if key == "default":
                key = "`default`"
            L.append(f"        static let {key} = {motion_expr(m)}")
        L.append("    }")

    # Haptics
    if ds.get("haptics"):
        L.append("")
        L.append("    enum Haptics {")
        for name, h in ds["haptics"].items():
            body = HAPTIC_BODY.get(h, "")
            L.append(f"        static func {camel(name)}() {{ {body} }}")
        L.append("    }")

    L.append("}")
    L.append("")
    return "\n".join(L)

# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(
        description="Export an iOS-profile DESIGN.md to SwiftUI + Asset Catalog.")
    ap.add_argument("design", help="path to DESIGN.md")
    ap.add_argument("--out", default="build",
                    help="standalone mode: write <out>/Assets.xcassets + <out>/DesignSystem.swift")
    ap.add_argument("--into", metavar="ASSETS.xcassets",
                    help="integrate into an EXISTING project: path to the project's Assets.xcassets. "
                         "Merges *.colorset into it WITHOUT touching its Contents.json or AppIcon, and "
                         "writes DesignSystem.swift to the catalog's parent dir (unless --swift-out).")
    ap.add_argument("--swift-out", metavar="PATH",
                    help="in --into mode, where to write DesignSystem.swift (a file path, or a dir). "
                         "Default: the parent directory of the --into catalog (the source folder).")
    ap.add_argument("--accent-name", default="AccentColor",
                    help="accent color set name; in --into mode this overwrites the project's existing "
                         "AccentColor, making the app's global accent come from DESIGN.md")
    args = ap.parse_args()

    ds = read_front_matter(args.design)
    if ds.get("platform") != "ios":
        print(f"warning: platform is {ds.get('platform')!r}, expected 'ios' — exporting anyway", file=sys.stderr)

    swift = build_swift(ds, None)

    # ---- Integrate mode: merge into an existing project catalog ----
    if args.into:
        catalog = args.into.rstrip("/")
        if not os.path.isdir(catalog):
            sys.exit(f"error: --into target does not exist or is not a directory: {catalog}")
        if not catalog.endswith(".xcassets"):
            print(f"warning: --into target doesn't look like an .xcassets: {catalog}", file=sys.stderr)

        custom, skipped, overwritten = write_colorsets(ds, catalog, args.accent_name,
                                                        write_root_contents=False)

        if args.swift_out:
            swift_path = args.swift_out
            if os.path.isdir(swift_path):
                swift_path = os.path.join(swift_path, "DesignSystem.swift")
        else:
            swift_path = os.path.join(os.path.dirname(os.path.abspath(catalog)), "DesignSystem.swift")
        os.makedirs(os.path.dirname(swift_path) or ".", exist_ok=True)
        with open(swift_path, "w", encoding="utf-8") as f:
            f.write(swift)

        print(f"✓ merged {len(custom)} color set(s) into {catalog}: {', '.join(custom)}")
        if overwritten:
            note = (f"  (incl. {args.accent_name} — the app's global accent now comes from DESIGN.md)"
                    if args.accent_name in overwritten else "")
            print(f"  overwrote existing set(s): {', '.join(overwritten)}{note}")
        if skipped:
            print(f"  system colors (resolved at runtime, no asset): {', '.join(skipped)}")
        print(f"✓ {swift_path}")
        print("  next: build the project. If the target does NOT use a synchronized file group, "
              "add DesignSystem.swift to target membership manually.")
        return

    # ---- Standalone mode: fresh output dir ----
    os.makedirs(args.out, exist_ok=True)
    catalog = os.path.join(args.out, "Assets.xcassets")
    custom, skipped, _ = write_colorsets(ds, catalog, args.accent_name, write_root_contents=True)
    swift_path = os.path.join(args.out, "DesignSystem.swift")
    with open(swift_path, "w", encoding="utf-8") as f:
        f.write(swift)

    print(f"✓ {catalog}  ({len(custom)} color sets: {', '.join(custom)})")
    if skipped:
        print(f"  system colors (resolved at runtime, no asset): {', '.join(skipped)}")
    print(f"✓ {swift_path}")

if __name__ == "__main__":
    main()
