#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
zenodo_dir="$(cd "${script_dir}/.." && pwd)"
version="${TESDAL_DATASET_VERSION:-1.0.0}"
staging="${1:-${zenodo_dir}/source_staging}"
dist="${2:-${zenodo_dir}/dist/canonical-v${version}}"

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

tar --sort=name --mtime='UTC 1970-01-01' --owner=0 --group=0 --numeric-owner \
    -C "${staging}" -cf - facts | zstd -T0 -10 -o "${dist}/tesdal-et-al-facts-checkpoints-v${version}.tar.zst"
tar --sort=name --mtime='UTC 1970-01-01' --owner=0 --group=0 --numeric-owner \
    -C "${staging}" -cf - supporting | zstd -T0 -10 -o "${dist}/tesdal-et-al-supporting-checkpoints-v${version}.tar.zst"

cp "${staging}/SOURCE_MANIFEST.csv" "${dist}/SOURCE_MANIFEST.csv"
cp "${staging}/SOURCE_SHA256SUMS" "${dist}/SOURCE_SHA256SUMS"
cp "${staging}/SOURCE_BUILD_SUMMARY.json" "${dist}/SOURCE_BUILD_SUMMARY.json"
cp "${zenodo_dir}/README.md" "${dist}/README.md"
cp "${zenodo_dir}/SOURCE_DATA.md" "${dist}/SOURCE_DATA.md"
cp "${zenodo_dir}/EXTERNAL_SOURCES.md" "${dist}/EXTERNAL_SOURCES.md"
cp "${zenodo_dir}/RESULT_COVERAGE.csv" "${dist}/RESULT_COVERAGE.csv"
cp "${zenodo_dir}/FIGURE_OUTPUTS.csv" "${dist}/FIGURE_OUTPUTS.csv"
cp "${zenodo_dir}/config/dataset_spec.json" "${dist}/dataset_spec.json"
cp "${zenodo_dir}/environment.yml" "${dist}/environment.yml"
cp "${zenodo_dir}/requirements.txt" "${dist}/requirements.txt"

(
  cd "${dist}"
  sha256sum tesdal-et-al-*-checkpoints-v"${version}".tar.zst README.md SOURCE_DATA.md \
    EXTERNAL_SOURCES.md \
    SOURCE_MANIFEST.csv SOURCE_SHA256SUMS SOURCE_BUILD_SUMMARY.json RESULT_COVERAGE.csv \
    FIGURE_OUTPUTS.csv \
    dataset_spec.json environment.yml requirements.txt > ZENODO_FILE_SHA256SUMS
)
du -h "${dist}"/*
