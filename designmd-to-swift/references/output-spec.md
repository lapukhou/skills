# Output spec — designmd-to-swift

What `scripts/generate.py` emits from a DESIGN.md, and why. Output scope is
**core**: colors, typography, layout.

## Files

The output dir is `<app-source-folder>/DesignSystem` — inside the project's Xcode
16+ synchronized-folder group, so every file below is in the build target with no
`project.pbxproj` edits (see SKILL.md step 1). The generator clears these four
artifacts before each run, so removing a token from DESIGN.md removes it here too.

```
<app-source-folder>/DesignSystem/
├── Colors.xcassets/
│   ├── Contents.json                 # catalog root
│   └── <token>.colorset/Contents.json
├── DesignSystem+Color.swift          # extension Color { … }
├── DesignSystem+Font.swift           # enum AppFont { … }
└── DesignSystem+Layout.swift         # enum Spacing / enum Radius / View.dsCorner
```

## Colors

- Source: the `colors` map. A token `X` is the light value; a companion `X-dark`
  (if present) becomes the colorset's **dark appearance**. `*-dark` keys are not
  emitted as standalone colorsets.
- Hex (`#RGB`, `#RRGGBB`, `#RRGGBBAA`) → sRGB float components in `Contents.json`.
- Swift accessor: token name → camelCase (`secondary-label` → `secondaryLabel`),
  exposed as `static let` on `Color`, backed by `Color("<token-name>")` (main
  bundle). For a Swift package with resources, add `, bundle: .module`.
- **Collision guard**: if a name camelCases to one of SwiftUI's own `Color`
  statics (`primary`, `secondary`, `accentColor`, `black`, `white`, `gray`,
  `clear`, `red`…`brown`), the accessor is prefixed `ds` (e.g. `dsPrimary`) so the
  extension doesn't redeclare a built-in. The asset name is unchanged.

## Typography

- Source: the `typography` map. Each level → a `Font` under `enum AppFont`.
- **Namespaced under `AppFont`** (not `extension Font`) because SwiftUI already
  declares `Font.body`, `.headline`, `.largeTitle`, etc. — extending `Font` with
  those names is an *invalid redeclaration* (a `-parse` check misses it; only
  `-typecheck` catches it). Usage: `.font(AppFont.body)`.
- System families (`SF Pro`, `SF Pro Rounded`, `New York`, `SF Mono`, `System`) →
  `Font.system(<textStyle>, design: <design>, weight: <weight>)`, so it scales
  with Dynamic Type. `New York` → `.serif`, `SF Pro Rounded` → `.rounded`,
  `SF Mono` → `.monospaced`.
- Non-system families → `Font.custom("<family>", size: <pt>, relativeTo:
  <textStyle>)` (still Dynamic-Type-relative), with `.weight(...)` if needed.
- `textStyle` maps to `Font.TextStyle`: `title1` → `.title`, `caption1` →
  `.caption`; unknown → `.body`.

## Layout

- `spacing` and `rounded` (plain `px`/`pt` dimensions) → `CGFloat` constants under
  `enum Spacing` / `enum Radius` (non-dimension values are skipped).
- `shapes.cornerStyle` (default `continuous`) drives `View.dsCorner(_:)`, which
  clips to a `RoundedRectangle(cornerRadius:style:)` with the chosen style.

## Verification (the oracle)

1. **JSON**: all `Contents.json` parse as JSON.
2. **Swift**: `xcrun swiftc -typecheck <out>/*.swift` succeeds. Always
   `-typecheck`, never just `-parse` — parse passed even on the original buggy
   `extension Font` redeclaration; typecheck caught it.
3. **Round-trip**: generated counts match the token counts in the DESIGN.md.

## Deliberately out of scope

Component styles (the `components` block → ButtonStyle/view modifiers), motion,
haptics, and SF Symbol wiring. These belong in a separate, later generator if
wanted — keeping this one single-purpose keeps its oracle simple (does it
compile + round-trip).
