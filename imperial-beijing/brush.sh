#!/bin/bash
set -eu
textfile=$(mktemp)
trap 'rm -f "$textfile"' EXIT
cat capital/{regions,nav,layout,base,precincts,gardens,palaces,atlas,model}.js capital/index.html > "$textfile"
pyftsubset node_modules/@fontsource/ma-shan-zheng/files/*simpl*.woff --text-file="$textfile" --flavor=woff --output-file=capital/brush.woff
