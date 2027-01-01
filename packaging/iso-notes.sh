#!/bin/bash
# The release notes of an ISO: packaging/iso-notes.md with the newest part of the changelog.   iso-notes.sh FILE.iso COMMIT
cd "$(dirname "$(readlink -f "$0")")"; news=$(awk '/^ -- /{exit} /^  \* /{sub(/^  \* /,"- "); print}' changelog); [ -n "$news" ] || { echo "No news in the changelog" >&2; exit 1; }
while IFS= read -r l; do l=${l//@ISO@/$(basename "$1")}; l=${l//@SHA@/$2}; [ "$l" = @NEWS@ ] && l=$news; printf '%s\n' "$l"; done < iso-notes.md
