#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dataset_dir="$(cd "${script_dir}/.." && pwd)"
staging="${1:-${dataset_dir}/source_staging}"
dist="${2:-${dataset_dir}/dist}"

for required in facts supporting SOURCE_MANIFEST.csv SOURCE_SHA256SUMS SOURCE_BUILD_SUMMARY.json; do
  if [[ ! -e "${staging}/${required}" ]]; then
    echo "Missing staged source-record member: ${staging}/${required}" >&2
    exit 1
  fi
done

mkdir -p "${dist}"
python="${PYTHON:-python3}"
"${python}" "${script_dir}/validate_source_record.py" \
  --source-root "${staging}" --manifest "${staging}/SOURCE_MANIFEST.csv"

if command -v pigz >/dev/null 2>&1; then
  compressor=(pigz -n -9 -p "${TESDAL26_COMPRESSION_THREADS:-16}")
else
  compressor=(gzip -n -9)
fi

tar --sort=name --mtime='UTC 1970-01-01' --owner=0 --group=0 --numeric-owner \
    -C "${staging}" -cf - facts | "${compressor[@]}" > "${dist}/tesdal26_facts_output.tgz"
tar --sort=name --mtime='UTC 1970-01-01' --owner=0 --group=0 --numeric-owner \
    -C "${staging}" -cf - supporting | "${compressor[@]}" > "${dist}/tesdal26_supporting_data.tgz"

cp "${staging}/SOURCE_MANIFEST.csv" "${dist}/SOURCE_MANIFEST.csv"
cp "${staging}/SOURCE_SHA256SUMS" "${dist}/SOURCE_SHA256SUMS"
cp "${staging}/SOURCE_BUILD_SUMMARY.json" "${dist}/SOURCE_BUILD_SUMMARY.json"
cp "${dataset_dir}/RELEASE_README.md" "${dist}/README.md"
cp "${dataset_dir}/SOURCE_DATA.md" "${dist}/SOURCE_DATA.md"
cp "${dataset_dir}/EXTERNAL_SOURCES.md" "${dist}/EXTERNAL_SOURCES.md"
cp "${dataset_dir}/RESULT_COVERAGE.csv" "${dist}/RESULT_COVERAGE.csv"
cp "${dataset_dir}/FIGURE_OUTPUTS.csv" "${dist}/FIGURE_OUTPUTS.csv"
cp "${dataset_dir}/config/dataset_spec.json" "${dist}/dataset_spec.json"
cp "${dataset_dir}/environment.yml" "${dist}/environment.yml"
cp "${dataset_dir}/requirements.txt" "${dist}/requirements.txt"

(
  cd "${dist}"
  sha256sum tesdal26_facts_output.tgz tesdal26_supporting_data.tgz README.md SOURCE_DATA.md \
    EXTERNAL_SOURCES.md \
    SOURCE_MANIFEST.csv SOURCE_SHA256SUMS SOURCE_BUILD_SUMMARY.json RESULT_COVERAGE.csv \
    FIGURE_OUTPUTS.csv \
    dataset_spec.json environment.yml requirements.txt > FILE_SHA256SUMS
)
du -h "${dist}"/*
