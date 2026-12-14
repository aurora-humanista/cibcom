#!/usr/bin/env bash
# Clones Cockshott's repository (wc22m/ukgreen) at a fixed commit and compiles, UNCHANGED, the three
# files LabVal.java uses. None of this goes into the cibcom git (.deps/ is ignored).
# Usage: bash scripts/fetch-original.sh
set -euo pipefail
. "$(dirname "$0")/env.sh"
COMMIT=ec22404
REPO="$ROOT/.deps/ukgreen"
if [ ! -d "$REPO/.git" ]; then
  # no autocrlf: Git for Windows would turn LF into CRLF and his CSV reader would break
  git -c core.autocrlf=false clone --quiet https://github.com/wc22m/ukgreen.git "$REPO"
fi
git -C "$REPO" -c advice.detachedHead=false checkout --quiet "$COMMIT"
current=$(git -C "$REPO" rev-parse --short=7 HEAD)
if [ "$current" != "$COMMIT" ]; then
  echo "fetch-original: expected commit $COMMIT and found $current" >&2
  exit 1
fi
P="$REPO/plancode/planning"
javac -encoding UTF-8 -nowarn -d "$ORIG" "$P/LabVal.java" "$P/csvfilereader.java" "$P/pcsv.java"
echo "ok: original ($COMMIT) compiled into $ORIG"
