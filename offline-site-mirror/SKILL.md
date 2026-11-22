---
name: offline-site-mirror
description: >-
  Create a self-contained local offline copy of a web page, slide deck, or
  presentation — including login-gated / paywalled / members-only content —
  by reusing the user's existing browser session. Use this whenever the user
  wants to download, save, archive, snapshot, back up, or "make a local copy"
  of a web page or presentation for offline viewing, ESPECIALLY when the content
  sits behind a login (course platforms, membership sites, slides.com / reveal.js
  decks, growth.design, Notion pages, internal dashboards). Trigger even if the
  user doesn't say "cookies" or "authenticated" — if a page needs a login and
  they want it offline, this is the skill. Also use when a plain download hits a
  sign-in wall and you need to authenticate the download with the user's session.
---

# Offline Site Mirror

Download a page and everything it needs into a folder that opens offline from
`file://`, authenticating with the session the user already has in one of their
real browsers. Built for content that a naive `wget` can't reach: it recurses
into CSS, follows `data-background-image` / `data-src` / `srcset` that JS-driven
decks use, and rewrites links to relative paths.

## When to reach for this

The user wants a page/deck/presentation available offline and either (a) it's
behind a login, or (b) a straight download produced a broken copy (missing
images, wrong fonts) because assets load dynamically. If the content is public
*and* static, a plain `curl`/`wget` may be enough — but this workflow still
produces a cleaner, portable result.

## The workflow

Four steps: get an authenticated session → mirror → verify it renders → clean up
the credential. Don't skip verification — a mirror that "downloaded fine" but
renders blank is the most common failure, and you can only catch it by loading it.

### 1. Get an authenticated session (cookies)

An automated/headless browser does **not** share cookies with the user's normal
browser, so hitting the URL there just redirects to a login wall. Instead, pull
the session from whichever everyday browser the user is already logged into.

```bash
python3 scripts/find_cookies.py <domain> --out /tmp/<domain>_cookies.txt
```

This scans Firefox (plaintext cookies — no prompt, usually the winner), the
Chromium family (Chrome/Arc/Brave/Edge — decrypted via a macOS Keychain key,
which pops a one-time access prompt the user must approve), and Safari. It picks
the browser that actually holds a **session** cookie and writes a Netscape cookie
jar. Read its stderr summary: if the only match is a CSRF or analytics cookie,
that browser is **not really logged in** — tell the user which browsers you
checked and ask them to log in (in Firefox if possible, since it's promptless).

If the user hasn't logged in anywhere yet, the cleanest fallback is: have them
open the page and sign in normally in Firefox, then rerun the finder.

### 2. Mirror the page

```bash
python3 scripts/mirror.py "<full-page-url>" \
    --cookies /tmp/<domain>_cookies.txt \
    --out <target-dir>
```

The script fetches the HTML, then crawls every same-host asset it references
(images, CSS, JS, fonts, SVG), recursing through CSS `url()` and `@import`. It
mirrors under `<target-dir>/<host>/...` so the original paths resolve, rewrites
same-host links to relative, and leaves external links (other domains) pointing
at the live web on purpose. It prints the entry-point `index.html` path.

Expect some skipped "404" lines — they're normal and harmless:
- **Legacy font fallbacks** (`.eot`, old `.woff`) that the server no longer hosts.
  Modern browsers use the `.woff2` the script *did* fetch.
- **Minified-JS fragments** like `'.concat(e,'` that look like `url()` paths but
  aren't real files. The script discards their 404 bodies automatically.

Don't chase these unless a *real* asset (a slide image, the theme CSS, a `.woff2`)
is among them — that would point at an auth or path problem worth fixing.

### 3. Verify it renders offline

This is the step that catches silent breakage. Open the local `index.html` in a
browser (the chrome-devtools MCP if available, otherwise tell the user the path)
and actually look at it:

- Load the entry `index.html`, screenshot the first view.
- For a deck, advance a couple of slides (e.g. `Reveal.slide(3)` via
  `evaluate_script`, or press arrow keys) and screenshot again — later slides use
  different background images, so this confirms assets beyond slide 1 resolved.
- Check the console for **errors** (not warnings). Zero errors + correct fonts,
  images, and layout = success.

If images or fonts are missing, inspect the failing URL in the page, re-derive
its real path (a relative asset resolves against the *page's directory*, not the
host root — verify with a quick `curl -o /dev/null -w '%{http_code}'`), and
adjust before re-mirroring.

### 4. Clean up the credential

The cookie jar holds a live session token — treat it like a password.

```bash
rm -f /tmp/<domain>_cookies.txt
```

Also delete any intermediate cookie dumps. Do this even if the user doesn't ask;
leaving a session token in `/tmp` is a real risk.

## Finishing up

Write a short `README.md` into the target folder: what it is, how to open it
(double-click `index.html`), what's included, and any deliberate omissions
(legacy `.eot` fonts, external links still live). Then report to the user the
folder path, the file/asset count and total size, and the verification result
(which slides you checked, console-error status).

## A note on rights

Reusing the user's own session to save content they can access is fine for
personal/offline use. But members-only or paywalled material usually can't be
redistributed — mention this once when the source is clearly gated, so the copy
stays a personal archive, not something re-shared.

## Files

- `scripts/find_cookies.py` — cross-browser session-cookie finder → Netscape jar.
  `python3 find_cookies.py <domain> [--out jar.txt] [--print]`
- `scripts/mirror.py` — authenticated recursive mirror with link rewriting.
  `python3 mirror.py <url> --cookies <jar> --out <dir> [--host <host>]`
