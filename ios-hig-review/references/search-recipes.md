# Search Recipes for `mcp__xcode__DocumentationSearch`

Apple's HIG is large and the search is semantic but query-sensitive. Reuse these queries; they reliably land on the right pages. When in doubt, run the query, scan the top 3 results, then refine with a more specific term from the result titles.

## Tactics that work

- **Lead with the noun, not the verb.** `"tab bars iOS"` beats `"how should tabs work"`.
- **Include the platform** when the topic differs across platforms: `"sheets iOS"`, `"toolbars iPadOS"`.
- **Combine HIG section + component:** `"Liquid Glass color"`, `"materials standard iOS"`, `"layout safe area"`.
- **For numbers and minimums**, search the property: `"tap target minimum size"`, `"Dynamic Type AX sizes"`, `"minimum font size widgets"`.
- **The result URL tells you which world you're in:**
  - `/design/human-interface-guidelines/...` — HIG design pages (your authority for design rules).
  - `/documentation/...` — developer docs (good for "which modifier maps to this rule").
- **One or two follow-up queries** with terms harvested from the first result are usually enough. Don't keep rephrasing the same idea.

## Recipe book by topic

### Liquid Glass & materials
- `"Liquid Glass design principles"` → top-level overview
- `"materials Liquid Glass content layer"` → the don't-use-in-content rule
- `"Liquid Glass color"` → tinting rules
- `"glass effect container SwiftUI"` → GlassEffectContainer rationale
- `"standard materials iOS thin thick"` → the four standard materials and when to use which
- `"adopting Liquid Glass navigation"` → tab bar / sidebar adaptation

### Navigation & structure
- `"tab bars best practices"` → tab count, hiding, badges
- `"tab bars iOS"` → iPhone-specific notes
- `"sidebar adaptable iPadOS"` → tabs that morph to sidebars
- `"toolbars navigation iOS"` → top bar, back/close
- `"navigation stack hierarchical"` → drill-down patterns
- `"search fields iOS"` → search placement (often the trailing tab in iOS 26)

### Modality (sheets, alerts, action sheets, popovers, full-screen cover)
- `"sheets modality iOS"`
- `"alerts iOS best practices"`
- `"action sheets confirmation dialog iOS"`
- `"popovers iOS iPadOS"`
- `"modality presentation iOS"`

### Layout & spacing
- `"layout safe area guides"`
- `"layout margins iOS"`
- `"layout adaptability orientation"`
- `"content margins"`
- `"reading width"` (use sparingly — Apple's "readable content guide" is mostly in UIKit docs)

### Typography
- `"typography iOS Dynamic Type sizes"`
- `"typography accessibility AX sizes"`
- `"supporting Dynamic Type"`
- `"system font SF Pro"`
- `"text styles headline body caption"`

### Color, dark mode, contrast
- `"color iOS HIG system colors"`
- `"Dark Mode iOS adaptive"`
- `"increase contrast accessibility"`
- `"differentiate without color"`

### SF Symbols & icons
- `"SF Symbols rendering modes"`
- `"SF Symbols hierarchical palette multicolor"`
- `"app icons iOS layers"` (iOS 26 layered icons)
- `"icons HIG action"` (toolbar icons for common actions)

### Accessibility
- `"accessibility VoiceOver labels"`
- `"accessibility Dynamic Type contrast"`
- `"Reduce Motion accessibility"`
- `"Reduce Transparency"`
- `"Assistive Access"`

### Buttons & controls
- `"buttons HIG iOS prominent"`
- `"glass button style"` / `"glassProminent button style"`
- `"toggles sliders iOS"`
- `"controls iOS HIG"`

### Lists, forms, data
- `"lists and tables iOS"` (note iOS 26's grouped list refresh)
- `"forms grouped iOS"`
- `"charting data HIG"`

### Writing & copy
- `"writing best practices HIG"`
- `"error messages writing"`
- `"button labels capitalization"`

### iOS 26 specifics
- `"adopting Liquid Glass visual refresh"`
- `"adopting Liquid Glass organization and layout"`
- `"adopting Liquid Glass navigation"`
- `"adopting Liquid Glass menus and toolbars"`

## When the result is too broad

If a query returns 20 mid-relevance hits, narrow with:
- A platform: append `"iOS"` or `"iPadOS"`
- A subsection word: `"best practices"`, `"specifications"`, `"developer documentation"`
- The HIG section heading from a partial match (e.g., if a hit's title says `"Materials: Standard materials"`, re-query with `"standard materials iOS"`)

## When the result is too narrow / wrong

- Drop platform suffix.
- Replace component name with the *user action* it serves (e.g., instead of `"UIAlertController"` try `"alerts iOS"`).
- Look for the related HIG section in any result's "Related" footer — those links are usually exactly what you wanted.

## Citation format

When citing in your response, link to the canonical HIG URL pattern:

```
https://developer.apple.com/design/human-interface-guidelines/<topic>
```

e.g.:
- `https://developer.apple.com/design/human-interface-guidelines/tab-bars`
- `https://developer.apple.com/design/human-interface-guidelines/materials`
- `https://developer.apple.com/design/human-interface-guidelines/typography`

For technology overviews:
- `https://developer.apple.com/documentation/TechnologyOverviews/liquid-glass`
- `https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass`

Only cite URLs that `DocumentationSearch` actually returned — don't reconstruct guesses.
