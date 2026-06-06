# iOS aesthetic levers

Native ways to give a DESIGN.md a point of view. Spend a few deliberately; keep
everything else calm and systemic. Each move stays inside the accessibility gates
(§E of the contract) — tinted neutrals still pass AA, custom fonts still scale
with Dynamic Type, glass still has an opaque fallback.

- **Tinted neutrals** — mix a few percent of the brand hue into the label and
  background tiers instead of pure system gray. The single highest-leverage move;
  it warms or cools the whole UI while staying semantic. Keep it a whisper, and
  re-check contrast (E1) after tinting.
- **A type voice** — pick a `fontDesign` personality (rounded / serif = New York /
  monospaced) and a deliberate weight contrast (e.g. heavy display over regular
  body) rather than leaving everything SF Pro default. A custom display font is
  allowed only as the signature, and must scale with Dynamic Type (`UIFontMetrics`).
- **Two accents, not one** — a primary accent plus one supporting accent for
  selection, charts, and highlights. Tint; don't multiply colors.
- **A depth signature** — choose one material/elevation strategy (flat + tinted,
  glassy-layered, or hairline-bordered) and hold it consistently. Every
  translucent surface keeps an opaque Reduce-Transparency fallback.
- **A motion & haptics character** — restrained-silky or expressive-bouncy, chosen
  to fit the personality, not defaulted. Springs for kinetic change, easing for
  fade; respect Reduce Motion.
- **Dark as its own mood** — decide the dark palette's feel deliberately (true-black
  minimal vs warm dimmed charcoal); don't just invert light.
- **One signature move** — exactly one memorable thing; the limit is what keeps it
  intent and not noise.
