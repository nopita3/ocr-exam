#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
FONT_DIR="${SCRIPT_DIR}/fonts"

usage() {
  cat <<'EOF'
Usage:
  ./typst/build.sh compile <input.typ> [output.pdf]
  ./typst/build.sh watch   <input.typ> [output.pdf]
  ./typst/build.sh png        <input.typ> [output-prefix]
  ./typst/build.sh clean-figs <figures-dir>
  ./typst/build.sh fonts

Examples:
  ./typst/build.sh compile typst/examples/sample-handout.typ
  ./typst/build.sh watch   typst/examples/sample-handout.typ
  ./typst/build.sh png     typst/examples/sample-handout.typ /tmp/handout
EOF
}

if [[ $# -lt 1 ]]; then
  usage
  exit 1
fi

CMD="$1"
shift

case "$CMD" in
  compile)
    INPUT="${1:?Missing input .typ file}"
    OUTPUT="${2:-${INPUT%.typ}.pdf}"
    typst compile --root "${REPO_ROOT}" --font-path "${FONT_DIR}" "${INPUT}" "${OUTPUT}"
    echo "Built: ${OUTPUT}"
    ;;
  watch)
    INPUT="${1:?Missing input .typ file}"
    OUTPUT="${2:-${INPUT%.typ}.pdf}"
    typst watch --root "${REPO_ROOT}" --font-path "${FONT_DIR}" "${INPUT}" "${OUTPUT}"
    ;;
  png)
    INPUT="${1:?Missing input .typ file}"
    PREFIX="${2:-${INPUT%.typ}-page}"
    typst compile --root "${REPO_ROOT}" --font-path "${FONT_DIR}" --format png --ppi 200 "${INPUT}" "${PREFIX}-{p}.png"
    echo "Rendered PNGs: ${PREFIX}-*.png"
    ;;
  clean-figs)
    FIG_DIR="${1:?Missing figures directory}"
    rm -f "${FIG_DIR}"/*.aux "${FIG_DIR}"/*.log "${FIG_DIR}"/*-visual-qa.json "${FIG_DIR}"/*.pdf "${FIG_DIR}"/contact-sheet.png
    echo "Cleaned temporary TikZ/QA files in: ${FIG_DIR}"
    ;;
  fonts)
    typst fonts --font-path "${FONT_DIR}" --variants | grep -A 4 -iE "TH Sarabun New|Latin Modern Roman$|Latin Modern Math$"
    ;;
  *)
    usage
    exit 1
    ;;
esac
