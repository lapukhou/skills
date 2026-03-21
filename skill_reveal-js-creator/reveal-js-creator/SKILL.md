---
name: reveal-js-creator
description: >
  Create professional HTML slide presentations using the reveal.js framework.
  Use this skill whenever the user wants to create a presentation, slide deck,
  slides, or talks — even if they don't mention reveal.js by name. Also trigger
  when users say things like "make me a deck", "create slides for my talk",
  "presentation about X", or "help me prepare a keynote". Generates complete,
  self-contained HTML files that open directly in any browser.
---

# Reveal.js Presentation Creator

Generate polished, self-contained reveal.js HTML presentations that open directly in any browser with no setup required.

## Workflow

1. **Clarify the ask** — understand the topic, audience, desired length, and tone (technical talk, business pitch, educational lecture, etc.)
2. **Choose the right features** — pick theme, transition style, and features that match the content (code highlighting for dev talks, math for academic, auto-animate for storytelling)
3. **Generate the HTML** — write a complete, self-contained file using CDN-hosted reveal.js assets
4. **Save and tell the user** — write the file and let them know to open it in a browser

## HTML Template

Every presentation starts from this structure. Always use the CDN base URL `https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/` for all assets.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PRESENTATION TITLE</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/dist/reset.css">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/dist/reveal.css">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/dist/theme/black.css">
    <!-- Include when using code blocks: -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/plugin/highlight/monokai.css">
  </head>
  <body>
    <div class="reveal">
      <div class="slides">
        <!-- SLIDES GO HERE -->
      </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/dist/reveal.js"></script>
    <!-- Include plugin scripts as needed: -->
    <script src="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/plugin/highlight/highlight.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/plugin/notes/notes.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/plugin/markdown/markdown.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/plugin/math/math.js"></script>
    <script>
      Reveal.initialize({
        hash: true,
        plugins: [ RevealHighlight, RevealNotes, RevealMarkdown ]
      });
    </script>
  </body>
</html>
```

Only include plugin scripts and CSS that the presentation actually uses. Don't load the math plugin for a business deck, don't load highlight for a non-technical talk.

## Themes

Pick the theme that matches the audience and tone:

| Theme | Best for |
|-------|----------|
| `black` | Tech talks, developer conferences (dark bg, white text) |
| `white` | Business, corporate, clean presentations |
| `dracula` | Developer-focused, matches popular editor themes |
| `moon` | Evening/atmospheric, dark blue tones |
| `solarized` | Long-form, easy on the eyes |
| `simple` | Minimalist, content-forward |
| `serif` | Academic, literary, formal |
| `night` | Dark, understated |
| `league` | Bold, high-contrast |
| `sky` | Friendly, approachable |
| `beige` | Warm, inviting |
| `blood` | Dramatic, high-impact |

Change via: `dist/theme/THEME_NAME.css`

## Slide Structure

Each `<section>` is a slide. Nest sections for vertical (drill-down) slides.

```html
<!-- Simple slide -->
<section>
  <h2>Title</h2>
  <p>Content</p>
</section>

<!-- Vertical slide stack — main topic with drill-down details -->
<section>
  <section><h2>Overview</h2></section>
  <section><h3>Detail 1</h3></section>
  <section><h3>Detail 2</h3></section>
</section>
```

Use vertical slides for optional/supporting detail. Keep the main narrative on horizontal slides.

## Key Features Reference

For detailed syntax of all features below, read `references/features.md`.

### Fragments (incremental reveal)
Add `class="fragment"` to reveal elements one step at a time. Styles: `grow`, `shrink`, `fade-out`, `fade-up`, `fade-in-then-out`, `highlight-red`, `highlight-blue`, `highlight-green`, `strike`, `semi-fade-out`. Control order with `data-fragment-index`.

### Backgrounds
Set per-slide: `data-background-color`, `data-background-image`, `data-background-gradient`, `data-background-video`, `data-background-iframe`. Control opacity with `data-background-opacity`.

### Auto-Animate
Add `data-auto-animate` to consecutive slides. Match elements with `data-id`. Automatically animates position, size, color, opacity changes. Great for code evolution, diagram morphing, and storytelling.

### Code Blocks
Use `<pre><code class="language-X" data-trim data-line-numbers>`. Step through line highlights: `data-line-numbers="|1-3|5-8|"`. Wrap HTML-heavy code in `<script type="text/template">` to prevent parsing.

### Speaker Notes
Add `<aside class="notes">` inside any slide. Press S during presentation to open speaker view.

### Math (KaTeX)
Include the math plugin, initialize with `RevealMath.KaTeX`. Use `$...$` for inline, `$$...$$` for display math.

### Layout Helpers
- `r-fit-text` — auto-size text to fill the slide
- `r-stretch` — stretch an element (image, video) to fill remaining space
- `r-stack` — stack elements on top of each other (combine with fragments)
- `r-hstack` / `r-vstack` — horizontal/vertical flexbox stacks

## Configuration

Common config options to set in `Reveal.initialize({})`:

```javascript
{
  hash: true,           // URL reflects current slide
  controls: true,       // Navigation arrows
  progress: true,       // Progress bar
  center: true,         // Vertically center slides
  transition: 'slide',  // none|fade|slide|convex|concave|zoom
  slideNumber: true,    // Show slide numbers
  autoSlide: 0,         // Auto-advance (ms), 0 = off
  loop: false,          // Loop at end
  // Plugins array
  plugins: [ RevealHighlight, RevealNotes ]
}
```

Use the default 960x700 sizing unless the user requests otherwise. If content overflows, the fix is fewer items per slide, not a bigger canvas.
```

## Design Principles

- **One idea per slide.** Don't overcrowd. Max ~4 bullet points or ~5 lines of text per slide. If it doesn't fit in a single viewport at 16:9, it has too much content — split it or reduce.
- **Use fragments to pace delivery.** Bullet lists should almost always be fragmented so points appear one at a time.
- **Title slide first, summary slide last.** Always include a clear opening and closing.
- **Contrast matters.** Dark themes for code-heavy talks, light themes for text/image-heavy ones.
- **Speaker notes are valuable.** Add notes to guide the presenter, especially for complex slides.
- **Use auto-animate for "before/after" or progressive builds.** It's far more polished than multiple similar slides.
- **Use vertical slides for depth, not breadth.** Main story flows horizontally; supporting detail lives vertically.

## Common Patterns

### Title Slide
```html
<section>
  <h1>Talk Title</h1>
  <h3>Subtitle or Tagline</h3>
  <p><small>Author Name — Event Name — Date</small></p>
</section>
```

### Two-Column Layout
```html
<section>
  <h2>Comparison</h2>
  <div class="r-hstack" style="gap: 2rem; align-items: start;">
    <div style="flex: 1;">
      <h3>Before</h3>
      <p>Description</p>
    </div>
    <div style="flex: 1;">
      <h3>After</h3>
      <p>Description</p>
    </div>
  </div>
</section>
```

### Code Evolution with Auto-Animate
```html
<section data-auto-animate>
  <pre data-id="code"><code class="language-python" data-trim data-line-numbers>
def greet():
    print("Hello")
  </code></pre>
</section>
<section data-auto-animate>
  <pre data-id="code"><code class="language-python" data-trim data-line-numbers>
def greet(name):
    print(f"Hello, {name}!")

greet("World")
  </code></pre>
</section>
```

### Image with Caption
```html
<section>
  <h2>Architecture</h2>
  <img src="diagram.png" class="r-stretch">
  <p><small>System architecture overview</small></p>
</section>
```

### Agenda Slide with Fragments
```html
<section>
  <h2>Agenda</h2>
  <ol>
    <li class="fragment">Introduction & Motivation</li>
    <li class="fragment">Technical Deep Dive</li>
    <li class="fragment">Demo</li>
    <li class="fragment">Q&A</li>
  </ol>
</section>
```
