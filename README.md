# delta-lake-utils

Operational diagnostics and maintenance utilities for Delta Lake and Databricks environments.

**Release candidate:** 2.0.0 — compatibility and optimizer-safety refresh. This source branch does not itself publish to PyPI.

## 2.0.0 changes

- Python support updated to 3.10–3.13.
- Runtime dependency floors raised for modern Spark-era environments.
- Z-ORDER candidate estimation uses one approximate aggregate pass rather than one full distinct-count action per column.
- Automatic Z-ORDER selection is opt-in. Table layout should be driven by query patterns, not cardinality alone.
- `force=True` now overrides the maintenance-threshold no-op.
- Removed the unsupported blanket “up to 10x” performance claim.

## Installation

```bash
pip install "delta-lake-utils==2.0.0"
```

**Dependency model:** the base package does not install Spark. On open-source Spark, install `delta-lake-utils[spark]` to add PySpark and Delta Spark. On Databricks Runtime, install the base package only and use the Spark/Delta libraries supplied by the runtime. Do not install a second `delta-spark` distribution into DBR unless explicitly required and validated.

## Optional Spark dependencies\n\nOpen-source Spark environment:\n\n```bash\npip install "delta-lake-utils[spark]"\n```\n\nDatabricks Runtime: install only `delta-lake-utils`; the cluster provides Spark and Delta.\n\n## Quick start

```python
from pyspark.sql import SparkSession
from delta_utils import DeltaOptimizer

spark = SparkSession.builder.getOrCreate()
optimizer = DeltaOptimizer(spark)
result = optimizer.auto_optimize("/mnt/delta/orders", dry_run=True)
print(result.to_dict())
```

Execute maintenance only after reviewing the plan. Automatic Z-ORDER is disabled by default; enable it explicitly only after considering representative query patterns. For Databricks tables, evaluate platform-managed optimization and liquid clustering before manual Z-ORDER.

## Components

| Component | Responsibility |
|---|---|
| `DeltaOptimizer` | Table statistics, maintenance thresholds, compaction and optional Z-ORDER |
| `DeltaHealthChecker` | Small-file and table health diagnostics |
| `DeltaProfiler` | Basic read-operation timing and throughput |
| `CatalogAuditor` | Unity Catalog grant inspection |
| `MedallionGenerator` | Starter code templates for medallion layers |

## Compatibility and release discipline

- Python: 3.10–3.13.
- Spark/Delta: validate the matching Spark and Delta pair supplied by the target runtime.
- Databricks: test on the exact Databricks Runtime before production rollout.
- Open-source Spark: test with a matching `pyspark` / `delta-spark` pair.
- The auditor does not mutate permissions.
- Optimization is a write operation. Use dry runs and approvals before execution.

## Limitations

This is a utility library, not an autonomous table-tuning service. It does not infer optimal clustering from query logs, manage grants, or guarantee performance improvements. Benchmark with representative queries and retain before/after evidence.

## Development

```bash
pip install -e ".[dev]"
pytest -q
```

## License

MIT