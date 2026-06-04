# Mandatory HIG review

The HIG review is the second half of the Validate gate. The structural check (`validate.py`)
proves the file is *well-formed*; this review proves the design is *sound* against Apple's
Human Interface Guidelines. Both are required before a DESIGN.md is considered done or
exported.

**Why it's a gate, not advice:** a DESIGN.md is consumed by the agent before every UI task.
A guideline flaw baked into a token or a Do/Don't (a contrast that fails in dark mode, glass
in the content layer, a sub-44pt control, hard-coded font sizes) doesn't cause one bad
screen — it causes the same defect in *every* screen generated from the file. Fixing it once,
at the source, is far cheaper than catching it N times downstream. So it can't be skipped.

This skill does **not** re-encode HIG. The review is delegated to the **apple-hig-expert**
skill, which grounds its findings in live Apple documentation and returns citations. Your job
here is to drive that review against the right dimensions and act on what it returns.

## When to run

- After authoring a new DESIGN.md.
- After any substantive token/prose change (new colors, type, components, materials).
- Whenever the user explicitly asks to validate or "check" an iOS DESIGN.md.

Skip only for a pure re-export with no token changes since the last passing review.

## Procedure

1. **Run Part 1 first** (`validate.py` + export dry run). No point reviewing a file that
   doesn't parse.

2. **Invoke apple-hig-expert** with the DESIGN.md as the artifact. Ask it to review the
   **design-system decisions** (not a hypothetical screen) across the dimensions below, and
   to return findings with severity and HIG citations. Pass the file contents and be explicit
   that this is a token + prose design system for an iOS 26 app.

3. **Cover these dimensions** (this is the checklist the review must address — it mirrors the
   guardrails in the Do's/Don'ts, now actively verified against live docs):

   | Dimension | What the review checks |
   |---|---|
   | Color — adaptivity | every custom color defines light **and** dark (+ high-contrast where it matters) |
   | Color — contrast | text/background pairs ≥ 4.5:1 in **both** appearances (≥ 7:1 for small custom text) |
   | Color — system vs custom | structural colors use system semantics; custom reserved for identity |
   | Color — accent restraint | accent applied to one prominent control, not every bar button |
   | Typography | tokens use Dynamic Type `textStyle`, no hard-coded sizes; legible xSmall→AX5 |
   | Materials | Liquid Glass only in the functional layer; standard materials in content; clear-glass dim; Reduce Transparency fallback |
   | Shapes | continuous corners; capsule where appropriate; concentric nesting |
   | Components | ≤ 1–2 prominent buttons per screen; states are highlighted/selected/disabled (no hover); sane controlSize |
   | Touch & layout | every interactive target ≥ 44×44pt; safe areas, layout margins, readable width respected |
   | SF Symbols | rendering mode sensible; weight matched to text; scale, not fixed size |
   | Motion | spring defaults; a Reduce Motion fallback exists |

4. **Triage the findings:**
   - **Blocker** — a real HIG violation that would propagate into shipped screens
     (e.g. a custom text color failing contrast in dark mode; glass assigned to a content
     card; a component minHitTarget < 44pt; fixed font sizes).
   - **Advisory** — a judgment call or polish item where reasonable designs differ.

5. **Resolve blockers** by editing the tokens or the Do's/Don'ts prose in the DESIGN.md, then
   **re-run Part 1** (a fix can reintroduce a YAML or structural slip).

6. **Report to the user**: summarize the findings with their citations, what you changed, and
   any advisories you left. Do **not** export with unresolved blockers unless the user
   explicitly accepts them — and if they do, note the accepted exceptions in the report.

## Recording the outcome (optional)

If the user wants an audit trail, add a short HTML comment near the top of the DESIGN.md
prose noting that a HIG review ran and what was accepted, e.g.
`<!-- HIG-reviewed; accepted advisory: clear-glass scrim dim handled at call site -->`.
Don't fabricate a date — use one the user or the environment provides.
