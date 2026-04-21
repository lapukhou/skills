#!/usr/bin/env python3
"""
fetch_icon.py — download the 1200×1200 App Store icon for ONE app across regions.

Usage:
  python3 fetch_icon.py --id 544007664 --countries "us,gb" [--output .]

Reads appinfo JSON from:
  <output>/<app_id>-<slug>/<region>/appinfo.json

Saves icons directly into a per-region folder, with the date baked into the filename:
  <output>/<app_id>-<slug>/<region>/icon/ic_YYYYMMDD.png

- The date stamp (`ic_YYYYMMDD`, UTC) keeps historical snapshots as the developer
  updates their icon. Re-running on a different day creates a sibling file
  (e.g. `ic_20260420.png`, `ic_20260505.png`) rather than a sibling folder.
- Source: `data.icon` (FoxData returns a CDN URL ending in `/NNxNNw.png`).
- The URL is normalized to `/1200x1200w.png` via Apple's image service so the
  saved file is always full-resolution regardless of what size FoxData returned.

Folder resolution mirrors fetch_reviews.py / fetch_screenshots.py:
  1. If exactly one directory matching `<output>/<app_id>-*` exists → reuse it.
  2. If multiple → abort (caller must resolve).
  3. If none → probe `appInfo` for the first region, derive the slug, create the folder.

If a region's local appinfo JSON is missing, the script fetches it and writes it
into `<app_folder>/<region>/appinfo.json` before downloading the icon.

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


def normalize_icon_to_1200(url: str) -> str:
    # Icon URLs end with /NNxNNw.png (both dimensions set). Replace with /1200x1200w.EXT.
    return re.sub(r"/\d+x\d+w\.(png|jpe?g|webp)(?=$|\?)", r"/1200x1200w.\1", url)


def download(url: str, dest: str) -> int:
    req = urllib.request.Request(url, headers=BROWSER_HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(dest, "wb") as f:
        f.write(data)
    return len(data)


def main() -> int:
    p = argparse.ArgumentParser(
        description="Download the 1200×1200 App Store icon for one app across regions."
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

    print(f"Downloading 1200×1200 icon for app {app_id} × {total_regions} region(s) "
          f"(date stamp: ic_{date_str}).\n")

    for idx, region in enumerate(regions, start=1):
        region_l = region.lower()
        region_u = region.upper()
        print(f"[{idx}/{total_regions}] {region_u}")
        resp = load_region_appinfo(app_folder, region_l, app_id)
        icon_url = ((resp.get("data") or {}).get("icon") or "").strip()
        if not icon_url:
            print("         No icon URL in data.icon. Skipping.")
            total_fail += 1
            continue

        url_1200 = normalize_icon_to_1200(icon_url)
        dest_dir = os.path.join(app_folder, region_l, "icon")
        os.makedirs(dest_dir, exist_ok=True)
        dest = os.path.join(dest_dir, f"ic_{date_str}.png")

        try:
            size = download(url_1200, dest)
            print(f"         OK ({size} bytes) → {dest}")
            total_ok += 1
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError,
                OSError) as e:
            print(f"         FAILED: {e}")
            total_fail += 1
        time.sleep(0.2)

    print(f"\nDone. {total_ok} OK, {total_fail} failed.")
    print(f"FOLDER={app_folder}")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
