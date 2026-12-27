#!/bin/sh
# Publishes a release; the workflow then attaches the other files and renders the pictures.
#     tools/release.sh v1.0 path/to/HufBot.step
set -eu
[ $# -eq 2 ] || { echo "usage: $0 TAG STEPFILE" >&2; exit 1; }
gh release create "$1" "$2" --title "HufBot $1" --generate-notes
