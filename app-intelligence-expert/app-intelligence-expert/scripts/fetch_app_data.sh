#!/usr/bin/env bash
#
# fetch_app_data.sh — Fetch SensorTower iOS app data for multiple apps and countries.
#
# Usage:
#   ./fetch_app_data.sh --ids "544007664,835599320" --countries "us,gb,de" [--output ./data]
#
# Arguments:
#   --ids        Comma-separated App Store IDs (required)
#   --countries  Comma-separated 2-letter country codes (required)
#   --output     Output directory for JSON files (default: ./sensortower_data)
#
# Output structure:
#   <output_dir>/
#   ├── 544007664/
#   │   ├── us.json
#   │   ├── gb.json
#   │   └── de.json
#   └── 835599320/
#       ├── us.json
#       ├── gb.json
#       └── de.json
#
# Each JSON file contains the raw SensorTower API response for that app×country combination.
# Exit code 0 if all requests succeeded, 1 if any failed.

set -euo pipefail

API_BASE="https://app.sensortower.com/api/ios/apps"
OUTPUT_DIR="./sensortower_data"
IDS=""
COUNTRIES=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --ids)
            IDS="$2"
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

if [[ -z "$IDS" || -z "$COUNTRIES" ]]; then
    echo "Error: --ids and --countries are required." >&2
    echo "Usage: $0 --ids \"id1,id2\" --countries \"us,gb\"" >&2
    exit 1
fi

IFS=',' read -ra ID_ARRAY <<< "$IDS"
IFS=',' read -ra COUNTRY_ARRAY <<< "$COUNTRIES"

TOTAL=$(( ${#ID_ARRAY[@]} * ${#COUNTRY_ARRAY[@]} ))
CURRENT=0
FAILED=0

echo "Fetching data for ${#ID_ARRAY[@]} app(s) × ${#COUNTRY_ARRAY[@]} country/countries = $TOTAL request(s)"
echo "Output directory: $OUTPUT_DIR"
echo ""

for APP_ID in "${ID_ARRAY[@]}"; do
    APP_ID=$(echo "$APP_ID" | xargs)  # trim whitespace
    APP_DIR="$OUTPUT_DIR/$APP_ID"
    mkdir -p "$APP_DIR"

    for COUNTRY in "${COUNTRY_ARRAY[@]}"; do
        COUNTRY=$(echo "$COUNTRY" | xargs | tr '[:upper:]' '[:lower:]')
        CURRENT=$((CURRENT + 1))

        URL="${API_BASE}/${APP_ID}?country=${COUNTRY}"
        OUT_FILE="${APP_DIR}/${COUNTRY}.json"

        echo "[$CURRENT/$TOTAL] Fetching $APP_ID ($COUNTRY)..."

        HTTP_CODE=$(curl -s -o "$OUT_FILE" -w "%{http_code}" "$URL")

        if [[ "$HTTP_CODE" -eq 200 ]]; then
            SIZE=$(wc -c < "$OUT_FILE" | xargs)
            echo "         OK ($SIZE bytes) → $OUT_FILE"
        else
            echo "         FAILED (HTTP $HTTP_CODE) → $OUT_FILE"
            FAILED=$((FAILED + 1))
        fi

        # Rate limiting: small delay between requests
        sleep 0.5
    done
done

echo ""
echo "Done. $((TOTAL - FAILED))/$TOTAL succeeded."

if [[ $FAILED -gt 0 ]]; then
    echo "$FAILED request(s) failed."
    exit 1
fi
