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

**Dependency model:** the base package does not install Spark. Select an extra that matches the runtime; do not combine arbitrary Spark and Delta versions.

| Extra | PySpark | Delta Spark | Intended use |
|---|---|---|---|
| `spark35` | `>=3.5,<3.6` | `>=3.2,<3.3` | Open-source Spark 3.5 with Delta 3.2.x |
| `spark42` | `>=4.2,<4.3` | `>=4.4.1,<4.5` | Open-source Spark 4.2 with Delta 4.4.1 |

Open-source installs:

```bash
pip install "delta-lake-utils[spark35]"
# or
pip install "delta-lake-utils[spark42]"
```

Databricks Runtime: install the base package only and use the Spark/Delta libraries supplied by the runtime. Do not install a second `delta-spark` distribution into DBR unless explicitly required and validated. The exact DBR compatibility matrix must be verified on the target workspace.
## Quick start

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
- Spark 3.5 / Delta 3.2.x (`spark35`) and Spark 4.2 / Delta 4.4.1 (`spark42`) are exercised by the GitHub Actions integration matrix.
- Databricks: test on the exact Databricks Runtime before production rollout; managed runtime compatibility is not inferred from the open-source matrix.
- Never mix arbitrary `pyspark` / `delta-spark` versions; use a matching extra.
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