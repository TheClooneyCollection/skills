#!/bin/sh
# From the engineering-standards skill: https://github.com/TheClooneyCollection/skills/tree/main/skills/engineering-standards/tooling
# Change it there first, then copy it into projects.
set -eu
cd "$(dirname "$0")/.."
status=0
. ./scripts/style-env.sh
# Let SwiftLint discover the root and nested test configuration.
swiftlint lint --fix || status=1
swiftformat $paths --config .swiftformat || status=1
python3 scripts/style_format.py $paths || status=1
# Leave SwiftFormat as the final authority on whitespace after script edits.
swiftformat $paths --config .swiftformat || status=1
style_report
exit "$status"
