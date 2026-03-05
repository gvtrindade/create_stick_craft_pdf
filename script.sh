#!/bin/bash
# Craft PDF Generator - Batch Script
# Processes all images in a folder two by two, generating one PDF per pair

set -e

# ── Config ──────────────────────────────────────────────────────────────────
PYTHON_SCRIPT="$(dirname "$0")/create_stick_craft_pdf.py"
SUPPORTED_EXTENSIONS=("jpg" "jpeg" "png" "bmp" "webp" "tiff" "tif")

# ── Helpers ──────────────────────────────────────────────────────────────────
usage() {
    echo "Usage: $0 <images_folder> [output_folder]"
    echo ""
    echo "  images_folder   Folder containing image files"
    echo "  output_folder   Where to save PDFs (default: <images_folder>/output)"
    echo ""
    echo "Example: $0 ./photos ./pdfs"
    exit 1
}

is_image() {
    local file="$1"
    local ext="${file##*.}"
    ext="${ext,,}"  # lowercase
    for supported in "${SUPPORTED_EXTENSIONS[@]}"; do
        [[ "$ext" == "$supported" ]] && return 0
    done
    return 1
}

# ── Argument validation ───────────────────────────────────────────────────────
[[ $# -lt 1 ]] && usage

INPUT_FOLDER="${1%/}"   # Remove trailing slash
OUTPUT_FOLDER="${2:-$INPUT_FOLDER/output}"

[[ ! -d "$INPUT_FOLDER" ]] && { echo "❌ Folder not found: $INPUT_FOLDER"; exit 1; }
[[ ! -f "$PYTHON_SCRIPT" ]] && { echo "❌ Python script not found: $PYTHON_SCRIPT"; exit 1; }

mkdir -p "$OUTPUT_FOLDER"

# ── Collect images ────────────────────────────────────────────────────────────
mapfile -t IMAGES < <(
    find "$INPUT_FOLDER" -maxdepth 1 -type f | sort | while read -r f; do
        is_image "$f" && echo "$f"
    done
)

TOTAL=${#IMAGES[@]}

if [[ $TOTAL -eq 0 ]]; then
    echo "⚠️  No supported image files found in: $INPUT_FOLDER"
    echo "   Supported formats: ${SUPPORTED_EXTENSIONS[*]}"
    exit 0
fi

echo "🖼️  Found $TOTAL image(s) in: $INPUT_FOLDER"
echo "📁 Output folder: $OUTPUT_FOLDER"
echo ""

# ── Process pairs ─────────────────────────────────────────────────────────────
PAIR=1
SKIPPED=0

for (( i=0; i<TOTAL; i+=2 )); do
    IMG1="${IMAGES[$i]}"
    IMG2="${IMAGES[$i+1]:-}"

    if [[ -z "$IMG2" ]]; then
        echo "⚠️  Skipping unpaired image: $(basename "$IMG1")"
        (( SKIPPED++ ))
        break
    fi

    OUTPUT_PDF="$OUTPUT_FOLDER/craft_$(printf "%03d" $PAIR).pdf"

    echo "📄 Pair $PAIR: $(basename "$IMG1") + $(basename "$IMG2")"
    echo "   → $(basename "$OUTPUT_PDF")"

    if python3 "$PYTHON_SCRIPT" "$IMG1" "$IMG2" "$OUTPUT_PDF"; then
        echo "   ✅ Done"
    else
        echo "   ❌ Failed — check the images or python script"
    fi

    echo ""
    (( PAIR++ ))
done

# ── Summary ───────────────────────────────────────────────────────────────────
GENERATED=$(( PAIR - 1 ))
echo "════════════════════════════════════════"
echo "✅ PDFs generated : $GENERATED"
[[ $SKIPPED -gt 0 ]] && echo "⚠️  Unpaired images : $SKIPPED (odd number of files)"
echo "📁 Saved to       : $OUTPUT_FOLDER"
echo "════════════════════════════════════════"