#!/usr/bin/env python3
"""Generate an Asset Catalog + SwiftUI extensions from an iOS DESIGN.md.

Deterministic core of the `designmd-to-swift` skill. Parses the YAML front
matter of a DESIGN.md (produced by the `ios-design-md` skill) and emits:

  <out>/Colors.xcassets/                     color sets (light + dark)
  <out>/DesignSystem+Color.swift             Color extension (semantic accessors)
  <out>/DesignSystem+Font.swift              Font helpers (Dynamic Type)
  <out>/DesignSystem+Layout.swift            spacing/radius constants + corner helper

Design choices:
- Dark mode: token `X` (light) pairs with companion `X-dark` into one colorset.
- Typography is emitted Dynamic Type-first: Font.system(<textStyle>, design:, weight:)
  so it scales with the user's setting. The token's px size is a design default,
  not a hard pixel; custom (non-system) families use Font.custom(size:relativeTo:).
- Corners default to .continuous (squircle) per shapes.cornerStyle.

Usage: python3 generate.py <DESIGN.md> <output-dir>
"""
import sys, os, json, re, shutil
import yaml


# ---------- parsing helpers ----------

def load_front_matter(path):
    text = open(path, encoding="utf-8").read()
    if not text.lstrip().startswith("---"):
        raise SystemExit("ERROR: no YAML front matter (file must start with ---).")
    body = text.split("---", 2)
    if len(body) < 3:
        raise SystemExit("ERROR: unterminated YAML front matter.")
    return yaml.safe_load(body[1]) or {}


def hex_to_components(hexstr):
    """'#1A1C1E' / '#abc' / '#RRGGBBAA' -> dict of srgb float strings."""
    h = hexstr.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) == 6:
        h += "FF"
    if len(h) != 8:
        return None
    try:
        r, g, b, a = (int(h[i:i + 2], 16) for i in (0, 2, 4, 6))
    except ValueError:
        return None
    f = lambda v: f"{v / 255:.3f}"
    return {"red": f(r), "green": f(g), "blue": f(b), "alpha": f(a)}


def dim_to_pt(val):
    """'16px' / '16pt' / 16 / '9999px' -> float, or None if not a plain dimension."""
    if isinstance(val, (int, float)):
        return float(val)
    if not isinstance(val, str):
        return None
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*(px|pt)?\s*", val)
    return float(m.group(1)) if m else None


def ident(name):
    """'secondary-label' / 'caption-1' -> 'secondaryLabel' / 'caption1' (camelCase)."""
    parts = re.split(r"[-_ ]+", name.strip())
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:] if p)


# ---------- mappings ----------

TEXT_STYLE = {
    "largetitle": "largeTitle", "title1": "title", "title": "title",
    "title2": "title2", "title3": "title3", "headline": "headline",
    "subheadline": "subheadline", "body": "body", "callout": "callout",
    "footnote": "footnote", "caption1": "caption", "caption": "caption",
    "caption2": "caption2",
}
WEIGHT = {
    100: "ultraLight", 200: "thin", 300: "light", 400: "regular", 500: "medium",
    600: "semibold", 700: "bold", 800: "heavy", 900: "black",
}
SYSTEM_FAMILIES = {  # families that map to Font.system(..., design:)
    "sf pro": "default", "sf pro text": "default", "sf pro display": "default",
    "system": "default", "sf pro rounded": "rounded", "new york": "serif",
    "ny": "serif", "sf mono": "monospaced",
}
# SwiftUI's own static members on Color — don't redeclare these in our extension.
COLOR_BUILTINS = {
    "primary", "secondary", "accentColor", "black", "white", "gray", "clear",
    "red", "orange", "yellow", "green", "mint", "teal", "cyan", "blue",
    "indigo", "purple", "pink", "brown",
}


def font_design(fam, declared):
    if declared:
        d = str(declared).strip().lower()
        if d in ("default", "rounded", "serif", "monospaced"):
            return d
    f = (fam or "").strip().lower()
    if f in SYSTEM_FAMILIES:
        return SYSTEM_FAMILIES[f]
    if "rounded" in f:
        return "rounded"
    if "mono" in f:
        return "monospaced"
    if "new york" in f:
        return "serif"
    return "default"


def weight_name(w):
    try:
        return WEIGHT.get(int(w), "regular")
    except (TypeError, ValueError):
        return "regular"


def is_system_family(fam):
    return (fam or "").strip().lower() in SYSTEM_FAMILIES or not fam


# ---------- emitters ----------

def emit_colors(colors, out):
    """Returns (count, [swift accessor lines]). Pairs X with X-dark."""
    xc = os.path.join(out, "Colors.xcassets")
    os.makedirs(xc, exist_ok=True)
    json.dump({"info": {"author": "xcode", "version": 1}},
              open(os.path.join(xc, "Contents.json"), "w"), indent=2)
    base = {k: v for k, v in colors.items() if not k.endswith("-dark")}
    accessors, count = [], 0
    for name, light in base.items():
        lc = hex_to_components(str(light))
        if not lc:
            continue
        entries = [{"idiom": "universal",
                    "color": {"color-space": "srgb", "components": lc}}]
        dark = colors.get(name + "-dark")
        if dark:
            dc = hex_to_components(str(dark))
            if dc:
                entries.append({"idiom": "universal",
                                "appearances": [{"appearance": "luminosity", "value": "dark"}],
                                "color": {"color-space": "srgb", "components": dc}})
        cs = os.path.join(xc, f"{name}.colorset")
        os.makedirs(cs, exist_ok=True)
        json.dump({"colors": entries, "info": {"author": "xcode", "version": 1}},
                  open(os.path.join(cs, "Contents.json"), "w"), indent=2)
        member = ident(name)
        if member in COLOR_BUILTINS:          # avoid clobbering SwiftUI's own statics
            member = "ds" + member[:1].upper() + member[1:]
        accessors.append(f'    static let {member} = Color("{name}")')
        count += 1
    swift = ("import SwiftUI\n\n"
             "// Generated from DESIGN.md — semantic colors backed by Colors.xcassets.\n"
             "// Each adapts to light/dark automatically (uses the main bundle; for a\n"
             "// Swift package with resources, add `, bundle: .module` to each Color).\n"
             "// Names colliding with SwiftUI's built-ins are prefixed `ds`.\n"
             "public extension Color {\n" + "\n".join(accessors) + "\n}\n")
    open(os.path.join(out, "DesignSystem+Color.swift"), "w").write(swift)
    return count, accessors


def emit_typography(typo, out):
    lines, count = [], 0
    for name, spec in typo.items():
        if not isinstance(spec, dict):
            continue
        fam = spec.get("fontFamily")
        style = TEXT_STYLE.get(str(spec.get("textStyle", "")).lower(), "body")
        design = font_design(fam, spec.get("fontDesign"))
        weight = weight_name(spec.get("fontWeight"))
        d = "" if design == "default" else f", design: .{design}"
        w = "" if weight == "regular" else f", weight: .{weight}"
        if is_system_family(fam):
            expr = f"Font.system(.{style}{d}{w})"
        else:
            size = dim_to_pt(spec.get("fontSize")) or 17.0
            expr = f'Font.custom("{fam}", size: {size:g}, relativeTo: .{style})'
            if weight != "regular":
                expr += f".weight(.{weight})"
        lines.append(f"    static let {ident(name)} = {expr}")
        count += 1
    swift = ("import SwiftUI\n\n"
             "// Generated from DESIGN.md — typography mapped to Dynamic Type text styles,\n"
             "// so each scales with the user's preferred size. The px sizes in the source\n"
             "// are design defaults; the text style drives actual scaling.\n"
             "// Namespaced under AppFont so it never collides with SwiftUI's built-in\n"
             "// Font statics (.body, .headline, ...). Usage: .font(AppFont.body)\n"
             "public enum AppFont {\n" + "\n".join(lines) + "\n}\n")
    open(os.path.join(out, "DesignSystem+Font.swift"), "w").write(swift)
    return count


def emit_layout(spacing, rounded, shapes, out):
    cont = str((shapes or {}).get("cornerStyle", "continuous")).lower() == "continuous"
    style = "continuous" if cont else "circular"

    def consts(m):
        out_lines = []
        for k, v in (m or {}).items():
            pt = dim_to_pt(v)
            if pt is not None:
                out_lines.append(f"    public static let {ident(k)}: CGFloat = {pt:g}")
        return out_lines

    sp, rd = consts(spacing), consts(rounded)
    swift = (
        "import SwiftUI\n\n"
        "// Generated from DESIGN.md — spacing & corner-radius scales (points) and a\n"
        f"// continuous-corner helper (shapes.cornerStyle = {style}).\n\n"
        "public enum Spacing {\n" + "\n".join(sp) + "\n}\n\n"
        "public enum Radius {\n" + "\n".join(rd) + "\n}\n\n"
        "public extension View {\n"
        "    /// Clips to a rounded rectangle using the design system's corner style.\n"
        "    func dsCorner(_ radius: CGFloat) -> some View {\n"
        f"        clipShape(RoundedRectangle(cornerRadius: radius, style: .{style}))\n"
        "    }\n}\n")
    open(os.path.join(out, "DesignSystem+Layout.swift"), "w").write(swift)
    return len(sp), len(rd)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 generate.py <DESIGN.md> <output-dir>")
    src, out = sys.argv[1], sys.argv[2]
    fm = load_front_matter(src)

    # Idempotent propagation: clear the prior generated artifacts before writing,
    # so a token/level removed from DESIGN.md disappears from the project too
    # (otherwise stale colorsets/accessors would linger across runs). Scoped to the
    # four known outputs — never touches anything else in the DesignSystem folder.
    shutil.rmtree(os.path.join(out, "Colors.xcassets"), ignore_errors=True)
    for f in ("DesignSystem+Color.swift", "DesignSystem+Font.swift",
              "DesignSystem+Layout.swift"):
        try:
            os.remove(os.path.join(out, f))
        except FileNotFoundError:
            pass
    os.makedirs(out, exist_ok=True)

    ncol, _ = emit_colors(fm.get("colors", {}) or {}, out)
    ntyp = emit_typography(fm.get("typography", {}) or {}, out)
    nsp, nrd = emit_layout(fm.get("spacing", {}) or {}, fm.get("rounded", {}) or {},
                           fm.get("shapes", {}) or {}, out)

    report = {
        "source": src, "output": out, "name": fm.get("name"),
        "minTarget": fm.get("minTarget"),
        "generated": {"colorsets": ncol, "typography": ntyp,
                      "spacing": nsp, "radius": nrd},
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
