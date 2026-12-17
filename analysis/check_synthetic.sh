#!/bin/sh
set -eu
base=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
cat > "$tmp/input.csv" <<'CSV'
seed,arm,exhaustiveness,top1_rmsd_A,best_rmsd_A,seconds,top1_score,top1_contact_jaccard,status
2,B,16,1.0,0.8,20,-7.0,0.75,ok
1,A,4,2.0,1.7,5,-6.3,0.5,ok
1,B,16,2.1,2.0,15,-6.4,0.6,ok
2,A,4,3.0,2.1,10,-6.6,0.4,ok
CSV
Rscript "$base/analyze.R" "$tmp/input.csv" "$tmp/out" synthetic
test -s "$tmp/out/paired_plots.pdf"
Rscript - "$tmp/out" <<'RS'
p <- commandArgs(TRUE)[1]
arm <- read.csv(file.path(p, "arms_summary.csv"))
pair <- read.csv(file.path(p, "paired_summary.csv"))
raw <- read.csv(file.path(p, "paired_by_seed.csv"))
stopifnot(identical(raw$seed, c(1L, 2L)),
          identical(arm$top1_success_count, c(1L, 1L)),
          identical(arm$any_success_count, c(1L, 2L)),
          identical(arm$top1_success_percent, c(50L, 50L)),
          isTRUE(all.equal(pair$median_paired_time_ratio_B_over_A, 2.5)),
          isTRUE(all.equal(pair$median_paired_top1_delta_A, -.95)),
          pair$source_kind == "synthetic")
RS
head -n 4 "$tmp/input.csv" > "$tmp/incomplete.csv"
if Rscript "$base/analyze.R" "$tmp/incomplete.csv" "$tmp/incomplete-output" synthetic; then
  echo "Expected incomplete pairs to fail" >&2
  exit 1
fi
test ! -e "$tmp/incomplete-output"
sed '2s/ok$/failed/' "$tmp/input.csv" > "$tmp/failed.csv"
if Rscript "$base/analyze.R" "$tmp/failed.csv" "$tmp/failed-output" synthetic; then
  echo "Expected non-success status to fail" >&2
  exit 1
fi
test ! -e "$tmp/failed-output"
echo 'Synthetic regression checks passed'
