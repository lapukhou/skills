#!/usr/bin/env python3
"""
mirror.py — download a web page and every asset it needs into a self-contained
local copy that opens offline via file://.

Why not wget --mirror? Modern decks/apps (reveal.js, slides.com exports, most
SPAs) reference images through attributes wget doesn't follow — data-background-
image, data-src, srcset, and url() buried inside CSS. This crawler understands
those, recurses into CSS for fonts/backgrounds, and rewrites links to relative
paths so the copy is portable.

Strategy:
  - Mirror under OUT/<host>/<path> so the original directory structure is
    preserved. That means most relative and root-relative links already resolve
    correctly offline; we only rewrite same-host absolute/root-relative tokens
    to a relative path, and leave EXTERNAL links (other hosts) pointing at the
    live web on purpose.
  - Only follow assets on the page's own host. Cross-host <a href> links stay.
  - After each fetch, if the server returned a non-200 the body (a 404 HTML
    page) is discarded, so junk never lands on disk. Minified JS sometimes
    contains url(...) fragments that look like paths ('.concat(x,') — those
    404 and are dropped; they are not real assets and are safe to ignore.

Usage:
    python3 mirror.py <page-url> --cookies <jar.txt> --out <dir> [--host <host>]

Prints the entry-point index.html path on success.
"""
import os, re, sys, subprocess, argparse
from urllib.parse import urljoin, urlparse

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126 Safari/537.36")
TEXT_EXT = {".css", ".js", ".html", ".htm", ".svg"}
PATTERNS = [
    r'href=(["\'])(.*?)\1',
    r'src=(["\'])(.*?)\1',
    r'data-background-image=(["\'])(.*?)\1',
    r'data-background-video=(["\'])(.*?)\1',
    r'data-src=(["\'])(.*?)\1',
    r'data-preload-image=(["\'])(.*?)\1',
    r'poster=(["\'])(.*?)\1',
    r'url\((["\']?)(.*?)\1\)',
    r'@import\s+(["\'])(.*?)\1',
]
FOUR04_MARKERS = re.compile(rb"(?i)<!doctype html|<html|404: ?not found|<title>\s*404")

def is_text(url):
    return os.path.splitext(urlparse(url).path)[1].lower() in TEXT_EXT

class Mirror:
    def __init__(self, page, host, out, cookies):
        self.page = page
        self.host = host or urlparse(page).netloc
        self.out = out
        self.cookies = cookies
        self.visited = set()
        self.queue = []
        self.stats = {"ok": 0, "skip404": 0}

    def local_path(self, url):
        p = urlparse(url)
        path = p.path
        if path.endswith("/"):
            path += "index.html"
        return os.path.join(self.out, p.netloc, path.lstrip("/"))

    def fetch(self, url):
        dest = self.local_path(url)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            return dest
        r = subprocess.run(
            ["curl", "-sSL", "-b", self.cookies, "-A", UA,
             "-w", "%{http_code}", "-o", dest, url],
            capture_output=True, text=True)
        code = (r.stdout or "").strip()[-3:]
        if code != "200":
            self.stats["skip404"] += 1
            if os.path.exists(dest):
                os.remove(dest)
            return None
        # guard against soft-404s that return 200 with an HTML error body for a
        # non-text asset (e.g. an image path that resolves to a login page)
        if not is_text(url):
            with open(dest, "rb") as f:
                head = f.read(256)
            if FOUR04_MARKERS.search(head):
                os.remove(dest); self.stats["skip404"] += 1; return None
        self.stats["ok"] += 1
        return dest

    def process(self, local_file, base_url):
        with open(local_file, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        repl = {}
        for pat in PATTERNS:
            for m in re.finditer(pat, content):
                token = m.group(2)
                if (not token or token[0] in "#?" or token.startswith("data:")
                        or token.startswith(("mailto:", "javascript:", "tel:"))):
                    continue
                abs_url = urljoin(base_url, token)
                pu = urlparse(abs_url)
                if pu.scheme not in ("http", "https") or pu.netloc != self.host:
                    continue  # leave external links untouched
                dest = self.fetch(abs_url)
                if not dest:
                    continue
                if abs_url not in self.visited:
                    self.visited.add(abs_url)
                    if is_text(abs_url):
                        self.queue.append((abs_url, dest))
                repl[token] = os.path.relpath(dest, os.path.dirname(local_file))
        for token in sorted(repl, key=len, reverse=True):
            content = content.replace(token, repl[token])
        with open(local_file, "w", encoding="utf-8") as f:
            f.write(content)

    def run(self):
        os.makedirs(self.out, exist_ok=True)
        root = self.fetch(self.page)
        if not root:
            print("FATAL: could not fetch the page (auth failed? check cookies).", file=sys.stderr)
            sys.exit(1)
        self.visited.add(self.page)
        self.queue.append((self.page, root))
        while self.queue:
            url, local = self.queue.pop(0)
            print(f"process {url}", file=sys.stderr)
            self.process(local, url)
        # convenience entry point at the top of OUT
        idx = self.local_path(self.page)
        rel = os.path.relpath(idx, self.out)
        with open(os.path.join(self.out, "index.html"), "w") as f:
            f.write(f'<!doctype html><meta charset="utf-8">'
                    f'<meta http-equiv="refresh" content="0; url={rel}">'
                    f'<title>Offline copy</title>'
                    f'<p>Opening… <a href="{rel}">click here</a> if it does not load.</p>')
        print(f"\nfetched {self.stats['ok']} assets, "
              f"skipped {self.stats['skip404']} dead/non-200 refs", file=sys.stderr)
        print(os.path.join(self.out, "index.html"))  # stdout = entry point

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--cookies", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--host", default=None, help="host to keep local (default: page host)")
    args = ap.parse_args()
    Mirror(args.page, args.host, os.path.abspath(args.out), args.cookies).run()

if __name__ == "__main__":
    main()
