#!/usr/bin/env python3
"""
Strip HTML boilerplate from book chapter files, keeping only content text.

Usage:
    python clean_html.py <input.html> [output.txt]
    python clean_html.py <input.xhtml> [output.txt]
    python clean_html.py <folder>  # processes all .html/.xhtml files, outputs .txt next to them

If no output path is given, prints to stdout.
"""

import sys
import os
import re
from html.parser import HTMLParser
from pathlib import Path


# Tags whose content should be completely removed (not just the tags)
SKIP_TAGS = {
    "script", "style", "nav", "header", "footer", "aside",
    "iframe", "noscript", "svg", "form", "button", "input",
    "select", "textarea", "menu", "menuitem",
}

# Tags that indicate structural breaks (insert blank line)
BLOCK_TAGS = {
    "p", "div", "h1", "h2", "h3", "h4", "h5", "h6",
    "li", "tr", "blockquote", "pre", "section", "article",
    "br", "hr",
}


class ContentExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chunks = []
        self.skip_depth = 0
        self.current_tag = None

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        self.current_tag = tag

        # Skip content inside unwanted tags
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return

        if self.skip_depth > 0:
            return

        # Insert line breaks for block elements
        if tag in BLOCK_TAGS:
            self.chunks.append("\n\n")

        # Preserve heading markers
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(tag[1])
            self.chunks.append("#" * level + " ")

        # Preserve image references
        if tag == "img":
            attrs_dict = dict(attrs)
            src = attrs_dict.get("src", "")
            alt = attrs_dict.get("alt", "")
            if src:
                self.chunks.append(f"\n\n[IMAGE: {src}]")
                if alt:
                    self.chunks.append(f" (alt: {alt})")
                self.chunks.append("\n\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)

    def handle_data(self, data):
        if self.skip_depth > 0:
            return
        text = data.strip()
        if text:
            self.chunks.append(text)

    def get_text(self):
        raw = " ".join(self.chunks)
        # Collapse whitespace
        raw = re.sub(r"[ \t]+", " ", raw)
        # Normalize line breaks
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        # Clean up heading formatting
        raw = re.sub(r"\n\n\s*(#{1,6})\s*\n\n", r"\n\n\1 ", raw)
        return raw.strip()


def clean_html(html_content: str) -> str:
    """Extract readable text from HTML content."""
    extractor = ContentExtractor()
    extractor.feed(html_content)
    return extractor.get_text()


def process_file(input_path: str, output_path: str = None) -> str:
    """Process a single HTML file. Returns the cleaned text."""
    with open(input_path, "r", encoding="utf-8", errors="replace") as f:
        html = f.read()

    text = clean_html(html)

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)

    return text


def process_folder(folder_path: str):
    """Process all HTML files in a folder."""
    folder = Path(folder_path)
    html_files = (
        sorted(folder.glob("*.html"))
        + sorted(folder.glob("*.htm"))
        + sorted(folder.glob("*.xhtml"))
    )

    if not html_files:
        print(f"No HTML/XHTML files found in {folder_path}", file=sys.stderr)
        sys.exit(1)

    for html_file in html_files:
        out_file = html_file.with_suffix(".txt")
        process_file(str(html_file), str(out_file))
        print(f"Processed: {html_file.name} -> {out_file.name}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    target = sys.argv[1]

    if os.path.isdir(target):
        process_folder(target)
    elif os.path.isfile(target):
        output = sys.argv[2] if len(sys.argv) > 2 else None
        text = process_file(target, output)
        if not output:
            print(text)
    else:
        print(f"Not found: {target}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
