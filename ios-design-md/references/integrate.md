# Integrate — wiring DESIGN.md output into an Xcode project

Export produces `DesignSystem.swift` + color sets; integration puts them where the target
compiles and the OS resolves them. This is the step that turns the .md from a document into
something the running app obeys. The steps below are the ones verified end-to-end on a real
Xcode 26 project (build succeeded, light/dark resolved on-device).

## Locate the project

Find the `.xcodeproj` and the target's **source folder** and **asset catalog**:

```bash
find <project-root> -maxdepth 4 -name "*.xcodeproj" -o -name "*.xcassets" | grep -v Pods
```

A typical SwiftUI app: `App/App.xcodeproj` with sources in `App/App/` and the catalog at
`App/App/Assets.xcassets`. `DesignSystem.swift` goes in the source folder; color sets go into
that existing catalog.

## One-shot integration (preferred)

```bash
python3 scripts/export-ios.py path/to/DESIGN.md --into path/to/App/App/Assets.xcassets
```

What it does, and why each part matters:
- **Merges only `*.colorset` dirs** into the existing catalog. It does **not** write a root
  `Contents.json` — so the catalog's own `Contents.json` and `AppIcon.appiconset` survive.
  (Naively copying the whole exported `Assets.xcassets` over the project's would clobber
  AppIcon — that's the footgun this avoids.)
- **Overwrites `AccentColor`** from `tintColor`. This is usually what you want — the app's
  global accent becomes the DESIGN.md accent — but it's a real change to the project, so
  **tell the user** it happened. Use `--accent-name Foo` to target a different set, or rename
  the token's mapping if they don't want AccentColor touched.
- **Writes `DesignSystem.swift`** to the catalog's parent dir (the source folder) by default;
  `--swift-out <path-or-dir>` overrides.

The command prints what it merged, what it overwrote, and which system colors were skipped
(those resolve at runtime and intentionally have no asset).

## Manual fallback (if you can't run the script against the project)

1. Export to a temp dir: `export-ios.py DESIGN.md --out /tmp/ds`.
2. Copy **only the colorset folders** (never the whole catalog):
   `cp -R /tmp/ds/Assets.xcassets/*.colorset App/App/Assets.xcassets/`.
3. Copy `cp /tmp/ds/DesignSystem.swift App/App/DesignSystem.swift`.

## Make sure the target compiles the file

- **Xcode 16+ synchronized groups** (`PBXFileSystemSynchronizedRootGroup` in `project.pbxproj`):
  any file inside the source folder is auto-included — nothing to do. Check with
  `grep -c PBXFileSystemSynchronizedRootGroup App/App.xcodeproj/project.pbxproj`.
- **Older projects**: `DesignSystem.swift` must be added to the target manually (in Xcode:
  drag it in with "Add to target" checked), or it won't compile. Note this to the user — you
  generally can't edit `project.pbxproj` safely by hand.

## Consume the tokens

This is where the .md drives the pixels. UI code references the generated `DS` enum:

```swift
Text("Stillwater").font(DS.Typography.display).foregroundStyle(DS.Colors.label)
SomeCard().background(DS.Colors.bgSurface, in: DS.Radius.lg)
Button("Begin") { … }.buttonStyle(.glassProminent).tint(DS.Colors.accent)
```

Custom colors map to `Color("name")` (the asset catalog); system colors map to
`Color(uiColor: .label)` etc. (resolved at runtime). Typography stays scalable
(`Font.system(.body, design: .rounded)`), so Dynamic Type still works.

## Verify

A clean build is the proof the integration took:

```bash
xcodebuild -scheme <Scheme> -project App/App.xcodeproj \
  -destination 'platform=iOS Simulator,name=iPhone 17 Pro' build
```

Or ask the user to build in Xcode. If you want to demonstrate the adaptive colors actually
resolve, run on a booted simulator and flip the appearance:
`xcrun simctl ui booted appearance dark` — the custom accent should switch to its dark
variant and system backgrounds/labels should adapt.

## What integration does NOT do

- It doesn't add the "agent reads DESIGN.md before UI tasks" convention — that's a project
  rule (`CLAUDE.md` / hook), separate from this skill.
- It doesn't write your views for you. Generating screens that consume `DS.*` is normal
  SwiftUI work (hand off implementation questions to swiftui-expert-skill).
