# Delta Lake Utils 2.0.0 upgrade guide

## Why this is a major release

Version 2.0.0 raises the supported Python floor from 3.8 to 3.10 and refreshes the Spark/Delta compatibility bounds.

## Dependency model

The base package no longer installs PySpark or Delta Spark. This avoids pulling a second Spark distribution into managed platforms such as Databricks Runtime.

- Open-source Spark 3.5 / Delta 3.2.x: install `delta-lake-utils[spark35]`.
- Open-source Spark 4.2 / Delta 4.4.1: install `delta-lake-utils[spark42]`.
- Databricks Runtime: install the base package only and use the runtime-provided Spark/Delta libraries.
- The extras encode two explicit compatible dependency families. The CI integration matrix exercises real local Delta table read/write, metadata inspection, approximate Z-ORDER candidate estimation, dry-run maintenance, and the OPTIMIZE API on each family. They are not a claim that every patch version or managed Databricks Runtime has been tested.

## Behaviour changes

- `auto_zorder` now defaults to `False`. Z-ORDER is a physical layout decision and should not be inferred from column cardinality alone.
- Z-ORDER candidate estimation uses approximate distinct counts in one aggregate pass rather than repeated exact per-column scans.
- `force=False` skips maintenance when no configured maintenance threshold is exceeded. Use `force=True` only after reviewing the operational impact.
- The package no longer claims a generic 10x performance improvement.

## Compatibility validation required before publishing

- A supported Spark 3.5 / Delta 3.2 combination.
- A Spark 4.x / Delta 4.x combination, including Delta Lake 4.4.1 / Spark 4.2 where available.
- The exact Databricks Runtime(s) used by intended consumers, without replacing bundled Spark/Delta libraries.
- The Delta OPTIMIZE Python API and the new approximate cardinality scan on each target runtime.

## Release checklist

- [ ] Run unit tests and static checks.
- [ ] Build wheel and source distribution; run `twine check`.
- [ ] Test package import without PySpark installed.
- [x] Add CI matrix for Spark 3.5 / Delta 3.2.x and Spark 4.2 / Delta 4.4.1.
- [ ] Confirm both CI integration matrix jobs pass on the final release commit.
- [ ] Test exact target Databricks Runtime(s) in a real workspace; this cannot be simulated by the public GitHub runner.
- [ ] Benchmark the approximate cardinality scan.
- [ ] Configure PyPI Trusted Publishing.
- [ ] Publish 2.0.0 only after the matrix is green.