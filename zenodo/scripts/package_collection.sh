#!/usr/bin/env bash
set -euo pipefail

echo "package_collection.sh now packages the one canonical source-checkpoint record." >&2
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/package_source_record.sh" "$@"
