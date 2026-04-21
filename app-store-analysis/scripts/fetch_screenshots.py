#!/usr/bin/env python3
"""
fetch_screenshots.py — download 1200px App Store screenshots for ONE app across regions.

Usage:
  python3 fetch_screenshots.py --id 544007664 --countries "us,gb" [--output .]

Reads appinfo JSON from:
  <output>/<app_id>-<slug>/<region>/appinfo.json

Saves screenshots inside the region folder, grouped by date:
  <output>/<app_id>-<slug>/<region>/screenshots/ss_YYYYMMDD/NN.png

- The date stamp (`ss_YYYYMMDD`, UTC) keeps historical snapshots as the developer
  updates their App Store listing.
- Primary source: `data.screenshot.iphone` (FoxData already returns these at 1200x0w).
- Fallback order: `iphone` → `ipad` → `iphone65` → `iphoneD74`.
- All URLs are normalized to `/1200x0w.png` before download via the Apple image service,
  so fallback sources are also resized to 1200px width.

Folder resolution mirrors fetch_reviews.py:
  1. If exactly one directory matching `<output>/<app_id>-*` exists → reuse it.
  2. If multiple → abort (caller must resolve).
  3. If none → probe `appInfo` for the first region, derive the slug, create the folder.

If a region's local appinfo JSON is missing, the script fetches it and writes it
into `<app_folder>/<region>/appinfo.json` before downloading screenshots.

Exit 0 if every download succeeded, 1 otherwise.
"""

import argparse
import glob
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone

APPINFO_URL = "https://platform.foxdata.com/apiv1/ap-api/dashboard/as/appInfo"

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "*/*",
}


def slugify(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^A-Za-z0-9]+", "-", ascii_name).strip("-").lower()[:50].strip("-")
    return s or "app"


def fetch_appinfo(app_id: str, region: str) -> dict:
    url = (
        f"{APPINFO_URL}/{app_id}"
        f"?id={app_id}&region={region.upper()}&imageWidth=1200"
    )
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def resolve_app_folder(output: str, app_id: str, probe_region: str) -> str:
    matches = sorted(
        d for d in glob.glob(os.path.join(output, f"{app_id}-*")) if os.path.isdir(d)
    )
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise SystemExit(
            f"Error: multiple folders match '{app_id}-*' under '{output}':\n  "
            + "\n  ".join(matches)
            + "\nResolve manually (delete stale folders) before re-running."
        )
    resp = fetch_appinfo(app_id, probe_region)
    if resp.get("code") != 200:
        raise SystemExit(
            f"appInfo probe failed: code={resp.get('code')} msg={resp.get('msg')}"
        )
    name = ((resp.get("data") or {}).get("name") or "").strip()
    if not name:
        raise SystemExit("appInfo probe returned empty data.name")
    folder = os.path.join(output, f"{app_id}-{slugify(name)}")
    os.makedirs(folder, exist_ok=True)
    print(f"Created folder from appInfo probe: {folder} (name={name!r})")
    return folder


def load_region_appinfo(app_folder: str, region: str, app_id: str) -> dict:
    path = os.path.join(app_folder, region.lower(), "appinfo.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    print(f"         appinfo for {region.upper()} missing locally — fetching...")
    resp = fetch_appinfo(app_id, region)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(resp, f, ensure_ascii=False, indent=2)
    return resp


def get_screenshot_urls(data: dict) -> tuple[list[str], str | None]:
    ss = (data.get("data") or {}).get("screenshot") or {}
    for key in ("iphone", "ipad", "iphone65", "iphoneD74"):
        urls = ss.get(key) or []
        if urls:
            return list(urls), key
    return [], None


def normalize_to_1200(url: str) -> str:
    return re.sub(r"/\d+x0w\.(png|jpe?g|webp)(?=$|\?)", r"/1200x0w.\1", url)


def download(url: str, dest: str) -> int:
    req = urllib.request.Request(url, headers=BROWSER_HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(dest, "wb") as f:
        f.write(data)
    return len(data)


def main() -> int:
    p = argparse.ArgumentParser(
        description="Download 1200px App Store screenshots for one app across regions."
    )
    p.add_argument("--id", required=True,
                   help="single App Store ID (this skill analyzes one app per run)")
    p.add_argument("--countries", default="us",
                   help="comma-separated region codes (default: us)")
    p.add_argument("--output", default=".",
                   help="root directory under which the per-app folder is created/found")
    args = p.parse_args()

    app_id = args.id.strip()
    if "," in app_id:
        print("Error: --id must be a single App Store ID (no commas). "
              "This skill analyzes one app per run.", file=sys.stderr)
        return 2

    regions = [x.strip() for x in args.countries.split(",") if x.strip()]
    if not regions:
        print("Error: --countries must contain at least one region.", file=sys.stderr)
        return 2

    app_folder = resolve_app_folder(args.output, app_id, regions[0])
    print(f"App folder: {app_folder}")

    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    total_ok = 0
    total_fail = 0
    total_regions = len(regions)

    print(f"Downloading 1200px screenshots for app {app_id} × {total_regions} region(s) "
          f"(date stamp: ss_{date_str}).\n")

    for idx, region in enumerate(regions, start=1):
        region_l = region.lower()
        region_u = region.upper()
        print(f"[{idx}/{total_regions}] {region_u}")
        resp = load_region_appinfo(app_folder, region_l, app_id)
        urls, source_key = get_screenshot_urls(resp)
        if not urls:
            print("         No screenshots available (all device keys empty). Skipping.")
            continue
        print(f"         Source: data.screenshot.{source_key} ({len(urls)} URLs)")

        dest_dir = os.path.join(app_folder, region_l, "screenshots", f"ss_{date_str}")
        os.makedirs(dest_dir, exist_ok=True)

        for i, url in enumerate(urls, start=1):
            url_1200 = normalize_to_1200(url)
            dest = os.path.join(dest_dir, f"{i:02d}.png")
            try:
                size = download(url_1200, dest)
                print(f"         [{i:02d}] OK ({size} bytes) → {dest}")
                total_ok += 1
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
                    OSError) as e:
                print(f"         [{i:02d}] FAILED: {e}")
                total_fail += 1
            time.sleep(0.2)

    print(f"\nDone. {total_ok} OK, {total_fail} failed.")
    print(f"FOLDER={app_folder}")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
