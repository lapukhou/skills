# Reveal.js Features Reference

Comprehensive syntax reference for all reveal.js presentation features. Read this when you need detailed syntax for a specific feature.

## Table of Contents

1. [Fragments](#fragments)
2. [Backgrounds](#backgrounds)
3. [Auto-Animate](#auto-animate)
4. [Code Blocks & Syntax Highlighting](#code-blocks)
5. [Speaker Notes](#speaker-notes)
6. [Math (KaTeX)](#math)
7. [Layout Helpers](#layout-helpers)
8. [Transitions](#transitions)
9. [Media](#media)
10. [Advanced Configuration](#advanced-configuration)

---

## Fragments

Fragments reveal elements step-by-step within a single slide.

### Basic Usage
```html
<p class="fragment">Appears on click/keypress</p>
```

### All Fragment Styles
```html
<p class="fragment">fade-in (default)</p>
<p class="fragment grow">grow</p>
<p class="fragment shrink">shrink</p>
<p class="fragment fade-out">fade-out</p>
<p class="fragment fade-up">fade-up</p>
<p class="fragment fade-down">fade-down</p>
<p class="fragment fade-left">fade-left</p>
<p class="fragment fade-right">fade-right</p>
<p class="fragment fade-in-then-out">fade-in-then-out</p>
<p class="fragment fade-in-then-semi-out">fade-in-then-semi-out</p>
<p class="fragment semi-fade-out">semi-fade-out</p>
<p class="fragment highlight-red">highlight-red</p>
<p class="fragment highlight-blue">highlight-blue</p>
<p class="fragment highlight-green">highlight-green</p>
<p class="fragment highlight-current-red">highlight-current-red</p>
<p class="fragment highlight-current-blue">highlight-current-blue</p>
<p class="fragment highlight-current-green">highlight-current-green</p>
<p class="fragment strike">strike</p>
```

### Ordering
```html
<!-- Explicit order (0-based) -->
<p class="fragment" data-fragment-index="2">Third</p>
<p class="fragment" data-fragment-index="0">First</p>
<p class="fragment" data-fragment-index="1">Second</p>

<!-- Same index = appear together -->
<p class="fragment" data-fragment-index="0">Together A</p>
<p class="fragment" data-fragment-index="0">Together B</p>
```

### Nested Fragments
```html
<span class="fragment fade-in">
  <span class="fragment highlight-red">
    <span class="fragment fade-out">
      Fade in > Turn red > Fade out
    </span>
  </span>
</span>
```

### Custom Fragment CSS
```html
<style>
  .fragment.blur { filter: blur(5px); }
  .fragment.blur.visible { filter: none; }
</style>
<p class="fragment custom blur">Unblurs on reveal</p>
```
The `custom` class prevents the default fade-in behavior.

---

## Backgrounds

### Color
```html
<section data-background-color="#4d7e65">
<section data-background-color="rgb(70, 70, 255)">
<section data-background-color="aquamarine">
```

### Gradient
```html
<section data-background-gradient="linear-gradient(to bottom, #283b95, #17b2c3)">
<section data-background-gradient="radial-gradient(#283b95, #17b2c3)">
```

### Image
```html
<section data-background-image="image.jpg"
         data-background-size="cover"
         data-background-position="center"
         data-background-repeat="no-repeat"
         data-background-opacity="0.5">
```
- `data-background-size`: `cover` (default), `contain`, or pixel/percent values
- `data-background-opacity`: 0 to 1

### Video
```html
<section data-background-video="video.mp4,video.webm"
         data-background-video-loop="true"
         data-background-video-muted="true"
         data-background-size="cover"
         data-background-opacity="0.5">
```

### Iframe
```html
<section data-background-iframe="https://example.com"
         data-background-interactive>
```
`data-background-interactive` makes the iframe clickable (disables slide interaction).

### Background Transition
```html
<section data-background-transition="zoom">
<!-- Options: none, fade, slide, convex, concave, zoom -->
```

---

## Auto-Animate

Automatically animate matching elements between consecutive slides.

### Basic Usage
```html
<section data-auto-animate>
  <h2 data-id="title">Step 1</h2>
  <div data-id="box" style="width: 100px; height: 100px; background: blue;"></div>
</section>
<section data-auto-animate>
  <h2 data-id="title">Step 2</h2>
  <div data-id="box" style="width: 300px; height: 200px; background: red;"></div>
</section>
```

Elements match by `data-id` (preferred) or by identical text content + node type.

### Per-Element Settings
```html
<div data-id="box"
     data-auto-animate-delay="0.2"
     data-auto-animate-duration="0.8"
     data-auto-animate-easing="ease-in-out">
```

### Per-Slide Settings
```html
<section data-auto-animate
         data-auto-animate-easing="cubic-bezier(0.770, 0.000, 0.175, 1.000)"
         data-auto-animate-duration="1.5"
         data-auto-animate-unmatched="fade">
```

### Unmatched Elements
- `data-auto-animate-unmatched="true"` (default) — fade in new elements
- `data-auto-animate-unmatched="false"` — instantly show/hide

### Animation Groups
```html
<!-- Only same-ID slides animate together -->
<section data-auto-animate data-auto-animate-id="group-a">...</section>
<section data-auto-animate data-auto-animate-id="group-a">...</section>

<!-- This breaks into a separate group -->
<section data-auto-animate data-auto-animate-id="group-b">...</section>
```

### Break Animation
```html
<section data-auto-animate>Slide 1</section>
<section data-auto-animate data-auto-animate-restart>No animation from Slide 1</section>
```

### Animated CSS Properties
Auto-animate tracks these CSS properties by default: `opacity`, `color`, `background-color`, `padding`, `font-size`, `line-height`, `letter-spacing`, `border-width`, `border-color`, `border-radius`, `outline`, `outline-offset`.

### Code Block Animation
```html
<section data-auto-animate>
  <pre data-id="code"><code class="language-js" data-trim data-line-numbers>
const x = 1;
  </code></pre>
</section>
<section data-auto-animate>
  <pre data-id="code"><code class="language-js" data-trim data-line-numbers>
const x = 1;
const y = 2;
console.log(x + y);
  </code></pre>
</section>
```
Put `data-id` on the `<pre>`, not the `<code>`.

---

## Code Blocks

### Basic Syntax Highlighting
```html
<pre><code class="language-javascript" data-trim>
function hello() {
  console.log("world");
}
</code></pre>
```
- `data-trim` — remove leading/trailing whitespace
- `data-noescape` — don't escape HTML entities in code
- `class="language-X"` — force language (auto-detected otherwise)

### Line Numbers
```html
<!-- Show all line numbers -->
<pre><code data-trim data-line-numbers>
line 1
line 2
line 3
</code></pre>

<!-- Highlight specific lines -->
<pre><code data-trim data-line-numbers="2,4">
line 1
line 2 (highlighted)
line 3
line 4 (highlighted)
</code></pre>

<!-- Step through highlights (fragments) -->
<pre><code data-trim data-line-numbers="|1-2|3-4|">
first
second
third
fourth
</code></pre>
```

### Line Number Offset
```html
<pre><code data-trim data-line-numbers data-ln-start-from="7">
// Starts numbering at line 7
</code></pre>
```

### HTML Code Blocks
When showing HTML code, wrap in `<script type="text/template">` to prevent the browser from parsing it:
```html
<pre><code class="language-html" data-trim><script type="text/template">
<div class="example">
  <p>This HTML won't be parsed by the browser</p>
</div>
</script></code></pre>
```

---

## Speaker Notes

### Using aside element
```html
<section>
  <h2>Slide Title</h2>
  <p>Visible content</p>
  <aside class="notes">
    These notes are only visible in the speaker view (press S).
    Supports <strong>HTML</strong> formatting.
  </aside>
</section>
```

### Using data attribute
```html
<section data-notes="Short speaker note text here">
  <h2>Slide with notes</h2>
</section>
```

### Markdown Notes
```html
<aside class="notes" data-markdown>
  - Point one
  - Point two
  - **Bold point**
</aside>
```

### Pacing Timer
```javascript
Reveal.initialize({
  // Per-slide default timing (seconds)
  defaultTiming: 120,
  // Or total presentation time (seconds)
  totalTime: 2700,  // 45 minutes
});
```
Per-slide override: `<section data-timing="30">` (30 seconds for this slide).

---

## Math

### KaTeX Setup
```html
<script src="https://cdn.jsdelivr.net/npm/reveal.js@5.2.1/plugin/math/math.js"></script>
<script>
  Reveal.initialize({
    plugins: [ RevealMath.KaTeX ]
  });
</script>
```

### Inline Math
```html
<p>The formula $E = mc^2$ changed physics.</p>
```

### Display Math
```html
$$\sum_{i=1}^{n} x_i = x_1 + x_2 + \cdots + x_n$$
```

### Block Equation
```html
\[\begin{aligned}
\dot{x} &= \sigma(y - x) \\
\dot{y} &= \rho x - y - xz \\
\dot{z} &= -\beta z + xy
\end{aligned}\]
```

---

## Layout Helpers

### r-fit-text
Auto-size text to fill the slide without overflowing:
```html
<h2 class="r-fit-text">BIG HEADLINE</h2>
```

### r-stretch
Stretch an element to use remaining vertical space on the slide:
```html
<h2>Title</h2>
<img src="diagram.png" class="r-stretch">
<p>Caption below</p>
```
Only one `r-stretch` element per slide. Must be a direct child of the slide section.

### r-stack
Stack elements on top of each other (combine with fragments for reveal effects):
```html
<div class="r-stack">
  <img class="fragment fade-out" src="step1.png">
  <img class="fragment current-visible" src="step2.png">
  <img class="fragment" src="step3.png">
</div>
```

### r-hstack / r-vstack
Flexbox horizontal/vertical stacking:
```html
<div class="r-hstack">
  <div>Column 1</div>
  <div>Column 2</div>
  <div>Column 3</div>
</div>

<div class="r-vstack">
  <div>Row 1</div>
  <div>Row 2</div>
</div>
```

### Alignment helpers
Use with `r-hstack` / `r-vstack`:
- `items-stretch`, `items-start`, `items-center`, `items-end`
- `justify-start`, `justify-center`, `justify-end`, `justify-between`, `justify-around`

```html
<div class="r-hstack justify-between items-start">
  <div>Left-aligned</div>
  <div>Right-aligned</div>
</div>
```

### r-frame
Add a decorative border around an element:
```html
<img src="photo.jpg" class="r-frame">
```

---

## Transitions

### Global transition
```javascript
Reveal.initialize({
  transition: 'slide',        // none, fade, slide, convex, concave, zoom
  transitionSpeed: 'default',  // default, fast, slow
  backgroundTransition: 'fade'
});
```

### Per-slide transition
```html
<section data-transition="zoom">
<section data-transition="fade-in slide-out">
<section data-transition-speed="fast">
```

### Separate in/out transitions
```html
<section data-transition="slide-in fade-out">
```

---

## Media

### Lazy Loading
Use `data-src` instead of `src` for images, video, audio, and iframes to lazy-load:
```html
<img data-src="large-image.png">
<video data-src="video.mp4"></video>
<iframe data-src="https://example.com"></iframe>
```

### Auto-Play
```html
<video data-autoplay src="video.mp4"></video>
<audio data-autoplay src="audio.mp3"></audio>
```
Media auto-pauses when you leave the slide.

### Lightbox
```html
<!-- Image lightbox -->
<img src="thumb.png" data-preview-image>
<img src="thumb.png" data-preview-image="fullsize.png">

<!-- Video lightbox -->
<video src="video.mp4" data-preview-video></video>
<img src="poster.png" data-preview-video="video.mp4">

<!-- Link/iframe lightbox -->
<a href="https://example.com" data-preview-link>Open in overlay</a>
```

Sizing: `data-preview-fit="scale-down"` (default), `contain`, or `cover`.

---

## Advanced Configuration

### Full Config Reference
```javascript
Reveal.initialize({
  // -- Sizing --
  width: 960,
  height: 700,
  margin: 0.04,
  minScale: 0.2,
  maxScale: 2.0,

  // -- Navigation --
  controls: true,
  controlsTutorial: true,
  controlsLayout: 'bottom-right',  // or 'edges'
  keyboard: true,
  touch: true,
  mouseWheel: false,
  navigationMode: 'default',       // 'default', 'linear', 'grid'
  hash: false,
  history: false,
  jumpToSlide: true,

  // -- Display --
  progress: true,
  slideNumber: false,              // true, 'h.v', 'h/v', 'c', 'c/t'
  center: true,
  loop: false,
  rtl: false,
  shuffle: false,
  overview: true,
  help: true,
  pause: true,
  showNotes: false,

  // -- Fragments --
  fragments: true,
  fragmentInURL: true,

  // -- Auto-Slide --
  autoSlide: 0,
  autoSlideStoppable: true,

  // -- Transitions --
  transition: 'slide',
  transitionSpeed: 'default',
  backgroundTransition: 'fade',

  // -- Auto-Animate --
  autoAnimate: true,
  autoAnimateEasing: 'ease',
  autoAnimateDuration: 1.0,
  autoAnimateUnmatched: true,

  // -- Media --
  autoPlayMedia: null,
  preloadIframes: null,
  previewLinks: false,

  // -- Cursor --
  hideInactiveCursor: true,
  hideCursorTime: 5000,

  // -- Performance --
  viewDistance: 3,
  mobileViewDistance: 2,

  // -- PDF --
  pdfMaxPagesPerSlide: Infinity,
  pdfSeparateFragments: true,

  // -- Scroll View --
  scrollActivationWidth: 435,
  scrollProgress: 'auto',
  scrollSnap: false,
  scrollLayout: 'full',

  // -- Parallax --
  parallaxBackgroundImage: '',
  parallaxBackgroundSize: '',
  parallaxBackgroundHorizontal: null,
  parallaxBackgroundVertical: null,

  // -- Plugins --
  plugins: []
});
```

### Slide Visibility
```html
<!-- Completely hidden from presentation -->
<section data-visibility="hidden">...</section>

<!-- Visible but not counted in progress/numbering (must be at end) -->
<section data-visibility="uncounted">...</section>
```

### Slide State (custom CSS per slide)
```html
<section data-state="dim-background">...</section>
```
Adds `dim-background` as a class on the viewport element when this slide is active. Style with:
```html
<style>
  .dim-background .slide-background { opacity: 0.3; }
</style>
```

### PDF Export
Open presentation with `?print-pdf` query string, then Ctrl/Cmd+P > Save as PDF (landscape, no margins, background graphics enabled).

### Keyboard Shortcuts Reference
| Key | Action |
|-----|--------|
| N / Space | Next slide |
| P | Previous slide |
| Left / Right | Horizontal navigation |
| Up / Down | Vertical navigation |
| Esc / O | Overview mode |
| S | Speaker view |
| F | Fullscreen |
| B / . | Blackout/pause |
| G | Jump to slide |
| ? | Help overlay |
