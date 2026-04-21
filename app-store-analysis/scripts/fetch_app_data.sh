#!/usr/bin/env bash
#
# fetch_app_data.sh — Fetch FoxData iOS app data for ONE app across multiple regions.
#
# Usage:
#   ./fetch_app_data.sh --id 544007664 --countries "us,gb,de" [--output .]
#
# Arguments:
#   --id         Single App Store ID (required). The skill analyzes one app per run.
#   --countries  Comma-separated 2-letter country/region codes.
#                Case-insensitive; FoxData expects uppercase (us → US).
#                Default: "us".
#   --output     Root directory under which the per-app folder is created
#                (default: current directory).
#
# Output structure (region folders sit at the app-folder root, not inside appinfo/):
#   <output>/
#   └── <app_id>-<slug>/
#       ├── us/
#       │   └── appinfo.json
#       ├── gb/
#       │   └── appinfo.json
#       └── de/
#           └── appinfo.json
#
# The slug is determined from the FIRST region's response (`data.name`). It is
# ASCII-transliterated, lowercased, non-alphanumeric runs collapsed to `-`,
# trimmed, and truncated to 50 chars. Fallback = "app".
#
# The resolved folder path is printed on a line starting with `FOLDER=` so it
# can be captured by the caller.
#
# Exit code 0 if all requests succeeded, 1 if any failed.

set -euo pipefail

API_BASE="https://platform.foxdata.com/apiv1/ap-api/dashboard/as/appInfo"
IMAGE_WIDTH="1200"
OUTPUT_DIR="."
APP_ID=""
COUNTRIES="us"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --id)
            APP_ID="$2"
            shift 2
            ;;
        --countries)
            COUNTRIES="$2"
            shift 2
            ;;
        --output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        *)
            echo "Unknown argument: $1" >&2
            exit 1
            ;;
    esac
done

if [[ -z "$APP_ID" ]]; then
    echo "Error: --id is required." >&2
    echo "Usage: $0 --id APP_ID [--countries \"us,gb\"] [--output .]" >&2
    exit 1
fi

APP_ID=$(echo "$APP_ID" | xargs)

if [[ "$APP_ID" == *,* ]]; then
    echo "Error: --id must be a single App Store ID (no commas). This skill analyzes one app per run." >&2
    exit 1
fi

IFS=',' read -ra COUNTRY_ARRAY <<< "$COUNTRIES"

TOTAL=${#COUNTRY_ARRAY[@]}
CURRENT=0
FAILED=0
APP_ROOT=""  # resolved either from an existing folder or after the first fetch

# Reuse an existing {app_id}-* folder if one is already in place. This lets
# re-runs of the skill drop new data into an already-analyzed app folder
# instead of creating a second folder (e.g., if the store-side app name drifted).
shopt -s nullglob
EXISTING=("$OUTPUT_DIR"/"${APP_ID}"-*)
shopt -u nullglob
EXISTING_DIRS=()
for candidate in "${EXISTING[@]:-}"; do
    [[ -n "$candidate" && -d "$candidate" ]] && EXISTING_DIRS+=("$candidate")
done
if [[ ${#EXISTING_DIRS[@]} -eq 1 ]]; then
    APP_ROOT="${EXISTING_DIRS[0]}"
    echo "Reusing existing app folder: $APP_ROOT"
elif [[ ${#EXISTING_DIRS[@]} -gt 1 ]]; then
    echo "Error: multiple folders match '${APP_ID}-*' under '$OUTPUT_DIR':" >&2
    printf '  %s\n' "${EXISTING_DIRS[@]}" >&2
    echo "Resolve manually (delete stale folders) before re-running." >&2
    exit 1
fi

echo "Fetching data for app $APP_ID × ${TOTAL} region(s)"
echo "Output root: $OUTPUT_DIR"
echo ""

for COUNTRY in "${COUNTRY_ARRAY[@]}"; do
    COUNTRY_LOWER=$(echo "$COUNTRY" | xargs | tr '[:upper:]' '[:lower:]')
    COUNTRY_UPPER=$(echo "$COUNTRY_LOWER" | tr '[:lower:]' '[:upper:]')
    CURRENT=$((CURRENT + 1))

    URL="${API_BASE}/${APP_ID}?id=${APP_ID}&region=${COUNTRY_UPPER}&imageWidth=${IMAGE_WIDTH}"

    echo "[$CURRENT/$TOTAL] Fetching $APP_ID ($COUNTRY_UPPER)..."

    if [[ -z "$APP_ROOT" ]]; then
        # First iteration: fetch to temp, derive slug, create app folder, then move the file.
        TEMP_FILE=$(mktemp)
        HTTP_CODE=$(curl -s -o "$TEMP_FILE" -w "%{http_code}" "$URL")
        API_CODE=""
        if [[ "$HTTP_CODE" -eq 200 ]]; then
            API_CODE=$(grep -o '"code":[0-9]*' "$TEMP_FILE" | head -1 | cut -d: -f2 || echo "")
        fi
        if [[ "$HTTP_CODE" -ne 200 || "$API_CODE" != "200" ]]; then
            echo "         FAILED on first region (HTTP $HTTP_CODE, API $API_CODE) — cannot determine slug, aborting." >&2
            rm -f "$TEMP_FILE"
            exit 1
        fi

        APP_NAME=$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d.get('data',{}).get('name','') or '')" "$TEMP_FILE")
        SLUG=$(python3 -c "
import re, sys, unicodedata
name = sys.argv[1]
ascii_name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode('ascii')
s = re.sub(r'[^A-Za-z0-9]+', '-', ascii_name).strip('-').lower()[:50].strip('-')
print(s if s else 'app')
" "$APP_NAME")

        APP_ROOT="$OUTPUT_DIR/${APP_ID}-${SLUG}"
        REGION_DIR="$APP_ROOT/$COUNTRY_LOWER"
        mkdir -p "$REGION_DIR"
        OUT_FILE="${REGION_DIR}/appinfo.json"
        mv "$TEMP_FILE" "$OUT_FILE"

        SIZE=$(wc -c < "$OUT_FILE" | xargs)
        echo "         OK ($SIZE bytes) → $OUT_FILE"
        echo "         Resolved folder: ${APP_ROOT}"
    else
        REGION_DIR="$APP_ROOT/$COUNTRY_LOWER"
        mkdir -p "$REGION_DIR"
        OUT_FILE="${REGION_DIR}/appinfo.json"
        HTTP_CODE=$(curl -s -o "$OUT_FILE" -w "%{http_code}" "$URL")
        if [[ "$HTTP_CODE" -eq 200 ]]; then
            API_CODE=$(grep -o '"code":[0-9]*' "$OUT_FILE" | head -1 | cut -d: -f2 || echo "")
            SIZE=$(wc -c < "$OUT_FILE" | xargs)
            if [[ "$API_CODE" == "200" ]]; then
                echo "         OK ($SIZE bytes) → $OUT_FILE"
            else
                echo "         API ERROR (code=$API_CODE, $SIZE bytes) → $OUT_FILE"
                FAILED=$((FAILED + 1))
            fi
        else
            echo "         FAILED (HTTP $HTTP_CODE) → $OUT_FILE"
            FAILED=$((FAILED + 1))
        fi
    fi

    sleep 0.5
done

echo ""
echo "Done. $((TOTAL - FAILED))/$TOTAL succeeded."
echo "FOLDER=$APP_ROOT"

if [[ $FAILED -gt 0 ]]; then
    echo "$FAILED request(s) failed."
    exit 1
fi
