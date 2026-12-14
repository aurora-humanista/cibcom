#!/usr/bin/env bash
# Prepares the data the Java tests use and runs labval.Tests. Usage: bash scripts/java-tests.sh
set -euo pipefail
. "$(dirname "$0")/env.sh"
bash "$ROOT/scripts/generate.sh" 512 dense --csv > /dev/null
bash "$ROOT/scripts/generate.sh" 2048 sparse > /dev/null
bash "$ROOT/scripts/generate.sh" 256 dense > /dev/null
bash "$ROOT/scripts/generate.sh" 256 sparse > /dev/null
java -Xmx8g -Ddata="$(cygpath -w "$DATA")" -Droot="$(cygpath -w "$ROOT")" -cp "$CP_JAVA" labval.Tests
