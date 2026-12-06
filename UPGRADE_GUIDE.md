# Delta Lake Utils 2.0.0 upgrade guide

## Why this is a major release

Version 2.0.0 raises the supported Python floor from 3.8 to 3.10 and refreshes the Spark/Delta dependency ranges. Validate the exact Spark and Delta combination used by the target environment before upgrading.

## Behaviour changes

- `auto_zorder` now defaults to `False`. Z-ORDER is a physical layout decision and should not be inferred from column cardinality alone.
- Z-ORDER candidate estimation now uses approximate distinct counts in one aggregate pass rather than repeated exact per-column scans.
- `force=False` now skips maintenance when no configured maintenance threshold is exceeded. Use `force=True` only after reviewing the operational impact.
- The package no longer claims a generic 10x performance improvement. Performance must be benchmarked with representative queries.

## Compatibility strategy

The package metadata currently allows PySpark 3.5+ and Delta Spark 3.2+ below the next major release. Delta Spark itself constrains its compatible PySpark version. The range is not a claim that every possible pair has been tested.

Test at least these classes of environment before publishing:

- A supported Spark 3.5 / Delta 3.2 combination.
- A Spark 4.x / Delta 4.x combination, including the current Delta Lake 4.4.1 / Spark 4.2 line where available.
- The exact Databricks Runtime(s) used by intended consumers. Do not install a second `delta-spark` package into DBR unless explicitly required and validated.

## Release checklist

- [ ] Run unit tests and static checks.
- [ ] Build wheel and source distribution; run `twine check`.
- [ ] Test Spark 3.5 / Delta 3.2 in an isolated environment.
- [ ] Test Spark 4.2 / Delta 4.4.1 in an isolated environment.
- [ ] Test exact target Databricks Runtime(s) without replacing bundled Spark/Delta.
- [ ] Verify compaction and Z-ORDER APIs on each supported environment.
- [ ] Benchmark the approximate cardinality scan against the previous implementation.
- [ ] Configure PyPI Trusted Publishing for this repository.
- [ ] Publish 2.0.0 only after the matrix is green.