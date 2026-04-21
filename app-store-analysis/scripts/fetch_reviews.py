#!/usr/bin/env python3
"""
fetch_reviews.py — fetch FoxData reviews for ONE app across multiple regions within a date window.

Usage:
  python3 fetch_reviews.py --id 544007664 --countries "us,gb" [--months 6] [--output .]

Endpoint:
  POST https://platform.foxdata.com/apiv1/ap-api/comments/v2/page

The API honors `startTime` as unix seconds. We set it to (now - N months) and paginate
through `totalPage` to collect every review in the window.

Output structure (region folders sit at the app-folder root, matching fetch_app_data.sh):
  <output>/
  └── <app_id>-<slug>/
      ├── us/
      │   └── reviews.json
      └── gb/
          └── reviews.json

Folder resolution:
  1. If exactly one directory matching `<output>/<app_id>-*` exists → reuse it.
  2. If multiple match → abort with an error (caller must clean up first).
  3. If none match → fetch appInfo for the first region, derive the slug, create the folder.

Exit 0 if every region was fetched completely; 1 if any was partial or failed.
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
from datetime import datetime, timedelta, timezone

REVIEWS_URL = "https://platform.foxdata.com/apiv1/ap-api/comments/v2/page"
APPINFO_URL = "https://platform.foxdata.com/apiv1/ap-api/dashboard/as/appInfo"

BROWSER_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/plain, */*",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Origin": "https://platform.foxdata.com",
    "Referer": "https://platform.foxdata.com/",
}


def slugify(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^A-Za-z0-9]+", "-", ascii_name).strip("-").lower()[:50].strip("-")
    return s or "app"


def fetch_appinfo_name(app_id: str, region: str) -> str:
    url = (
        f"{APPINFO_URL}/{app_id}"
        f"?id={app_id}&region={region.upper()}&imageWidth=1200"
    )
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("code") != 200:
        raise RuntimeError(
            f"appInfo probe failed: code={data.get('code')} msg={data.get('msg')}"
        )
    name = ((data.get("data") or {}).get("name") or "").strip()
    if not name:
        raise RuntimeError("appInfo probe returned empty data.name")
    return name


def resolve_app_folder(output: str, app_id: str, probe_region: str) -> str:
    matches = sorted(glob.glob(os.path.join(output, f"{app_id}-*")))
    matches = [m for m in matches if os.path.isdir(m)]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise SystemExit(
            f"Error: multiple folders match '{app_id}-*' under '{output}':\n  "
            + "\n  ".join(matches)
            + "\nResolve manually (delete stale folders) before re-running."
        )
    # None exist — derive the slug via a live appInfo probe.
    name = fetch_appinfo_name(app_id, probe_region)
    slug = slugify(name)
    folder = os.path.join(output, f"{app_id}-{slug}")
    os.makedirs(folder, exist_ok=True)
    print(f"Created folder from appInfo probe: {folder} (name={name!r})")
    return folder


def fetch_reviews_page(app_id: str, region: str, page: int, page_size: int,
                       lang: str, start_time: int) -> dict:
    body = {
        "appId": app_id,
        "region": region.upper(),
        "store": "AS",
        "lastTs": None,
        "pageSize": page_size,
        "keywords": "",
        "starList": [1, 2, 3, 4, 5],
        "reply": None,
        "deleted": None,
        "startTime": start_time,
        "endTime": None,
        "type": "NEWEST",
        "currPage": page,
        "lang": lang,
    }
    req = urllib.request.Request(
        REVIEWS_URL,
        data=json.dumps(body).encode("utf-8"),
        headers=BROWSER_HEADERS,
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main() -> int:
    p = argparse.ArgumentParser(
        description="Fetch FoxData reviews for one app across multiple regions "
                    "(default window: last 6 months)."
    )
    p.add_argument("--id", required=True,
                   help="single App Store ID (this skill analyzes one app per run)")
    p.add_argument("--countries", default="us",
                   help="comma-separated region codes (default: us)")
    p.add_argument("--output", default=".",
                   help="root directory under which the per-app folder is created/found")
    p.add_argument("--months", type=int, default=6, help="months back from today (default 6)")
    p.add_argument("--lang", default="en-GB", help="response metadata language")
    p.add_argument("--page-size", type=int, default=1000)
    p.add_argument("--max-pages", type=int, default=50, help="safety cap")
    args = p.parse_args()

    app_id = args.id.strip()
    if "," in app_id:
        print("Error: --id must be a single App Store ID (no commas). "
              "This skill analyzes one app per run.", file=sys.stderr)
        return 2

    cutoff = int((datetime.now(timezone.utc) - timedelta(days=args.months * 30)).timestamp())
    regions = [x.strip() for x in args.countries.split(",") if x.strip()]
    if not regions:
        print("Error: --countries must contain at least one region.", file=sys.stderr)
        return 2

    app_folder = resolve_app_folder(args.output, app_id, regions[0])
    print(f"App folder: {app_folder}")

    total = len(regions)
    done_ok = 0
    done_partial = 0

    print(f"Fetching reviews for app {app_id} × {total} region(s), "
          f"window = last {args.months} months.\n")

    for idx, region in enumerate(regions, start=1):
        region_l = region.lower()
        region_u = region.upper()
        out_dir = os.path.join(app_folder, region_l)
        os.makedirs(out_dir, exist_ok=True)
        out_file = os.path.join(out_dir, "reviews.json")

        print(f"[{idx}/{total}] Fetching {app_id} ({region_u})...")

        collected: list[dict] = []
        total_in_window: int | None = None
        fetched_all = False
        last_error: str | None = None

        for page in range(1, args.max_pages + 1):
            try:
                resp = fetch_reviews_page(app_id, region_u, page, args.page_size,
                                          args.lang, cutoff)
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
                last_error = f"network: {e}"
                print(f"         ERROR page {page}: {e}")
                break

            if resp.get("code") != 200:
                last_error = f"api code={resp.get('code')} msg={resp.get('msg')}"
                print(f"         API ERROR page {page}: {last_error}")
                break

            data = resp.get("data") or {}
            items = data.get("list") or []
            if total_in_window is None:
                total_in_window = int(data.get("totalCount") or 0)

            collected.extend(items)
            total_pages = int(data.get("totalPage") or 1)

            if page >= total_pages or not items:
                fetched_all = True
                break

            time.sleep(0.3)

        payload = {
            "appId": app_id,
            "region": region_u,
            "months_back": args.months,
            "cutoff_unix_seconds": cutoff,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "total_in_window": total_in_window or 0,
            "count_collected": len(collected),
            "fetched_all": fetched_all,
            "last_error": last_error,
            "reviews": collected,
        }
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        if fetched_all and (total_in_window is None or len(collected) >= total_in_window):
            done_ok += 1
            print(f"         OK ({len(collected)}/{total_in_window} reviews) → {out_file}")
        else:
            done_partial += 1
            print(f"         PARTIAL ({len(collected)}/{total_in_window} reviews) → {out_file}")

    print(f"\nDone. {done_ok}/{total} complete, {done_partial} partial/failed.")
    print(f"FOLDER={app_folder}")
    return 0 if done_partial == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
