# Changelog

## 2.0.0 — 2026-12-06 (release candidate)

- Raise supported Python floor to 3.10.
- Refresh Spark, Delta Spark, Click, and pandas dependency ranges.
- Replace repeated exact per-column distinct scans in Z-ORDER candidate estimation with one approximate aggregate pass.
- Make automatic Z-ORDER selection opt-in.
- Implement the `force` override for maintenance thresholds.
- Remove unsupported blanket performance claims from package documentation.

## 1.0.0

Initial published release.