#!/bin/bash
# Audio Hijack post-recording script for DiarizeIT
# Usage: process-recording.sh <audio_file> [output_dir]
#
# Output structure: output_dir/YYYY/MM/DD/filename.md
# Runs in background to not block Audio Hijack

# Configuration
DIARIZE_IT="/Users/vell/work/projects/DiarizeIT/.venv/bin/diarize-it"
OUTPUT_BASE="${2:-/Users/vell/meetings}"
OUTPUT_FORMAT="md"

# HuggingFace token
export HF_TOKEN="${HF_TOKEN:-}"
export PATH="/opt/homebrew/bin:$PATH"

# Allow PyTorch to use system RAM when GPU memory is full (slower but won't crash)
export PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0

# Input validation
INPUT_FILE="${1:-}"
if [[ -z "$INPUT_FILE" || ! -f "$INPUT_FILE" ]]; then
    exit 1
fi

# Run processing in background
(
    LOG_FILE="$OUTPUT_BASE/diarize-it.log"

    # Create date-based directory structure
    YEAR=$(date +%Y)
    MONTH=$(date +%m)
    DAY=$(date +%d)
    OUTPUT_DIR="$OUTPUT_BASE/$YEAR/$MONTH/$DAY"
    mkdir -p "$OUTPUT_DIR"

    # Generate output filename
    BASENAME=$(basename "$INPUT_FILE")
    FILENAME="${BASENAME%.*}"
    OUTPUT_FILE="$OUTPUT_DIR/$FILENAME.$OUTPUT_FORMAT"

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Processing: $INPUT_FILE" >> "$LOG_FILE"

    if "$DIARIZE_IT" process "$INPUT_FILE" -f "$OUTPUT_FORMAT" -o "$OUTPUT_FILE" >> "$LOG_FILE" 2>&1; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Success: $OUTPUT_FILE" >> "$LOG_FILE"
        osascript -e "display notification \"$(basename "$OUTPUT_FILE")\" with title \"DiarizeIT\" subtitle \"Транскрипция готова\""
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Failed: $INPUT_FILE" >> "$LOG_FILE"
        osascript -e "display notification \"$(basename "$INPUT_FILE")\" with title \"DiarizeIT\" subtitle \"Ошибка обработки\""
    fi
) &

# Exit immediately, processing continues in background
exit 0
