"""Real Spark + Delta Lake compatibility smoke tests (CI matrix)."""
import os

import pytest

pyspark = pytest.importorskip("pyspark")
delta = pytest.importorskip("delta")


@pytest.fixture(scope="module")
def spark():
    from pyspark.sql import SparkSession
    from delta import configure_spark_with_delta_pip

    builder = (
        SparkSession.builder.master("local[2]")
        .appName("delta-lake-utils-compatibility")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    )
    session = configure_spark_with_delta_pip(builder).getOrCreate()
    yield session
    session.stop()


def test_delta_table_read_write_analyze_zorder_and_optimize(spark, tmp_path):
    from delta_utils import DeltaOptimizer

    table_path = str(tmp_path / "delta-table")
    rows = [
        (1, "north", 10.0),
        (2, "south", 20.0),
        (3, "north", 30.0),
        (4, "south", 40.0),
    ]
    spark.createDataFrame(rows, ["customer_id", "region", "amount"]).repartition(2).write.format(
        "delta"
    ).mode("overwrite").save(table_path)

    optimizer = DeltaOptimizer(spark, verbose=False)
    stats = optimizer.analyze_table(table_path)
    assert stats["num_files"] >= 1
    assert stats["total_size_mb"] > 0

    candidates = optimizer.recommend_zorder_columns(table_path, max_columns=2)
    assert isinstance(candidates, list)
    assert all(isinstance(column, str) for column in candidates)

    from delta_utils import DeltaHealthChecker
    health = DeltaHealthChecker(spark, verbose=False).check_table(table_path)
    assert health["table_path"] == table_path
    assert health["num_issues"] >= 0

    dry_run = optimizer.auto_optimize(table_path, dry_run=True)
    assert dry_run.files_before == dry_run.files_after

    # Exercise the DeltaTable.optimize API against a real local Delta transaction.
    executed = optimizer.auto_optimize(table_path, force=True, dry_run=False)
    assert executed.duration_seconds >= 0

    zordered = optimizer.auto_optimize(
        table_path, zorder_columns=["region"], force=True, dry_run=False
    )
    assert zordered.zorder_columns == ["region"]
    assert spark.read.format("delta").load(table_path).count() == 4
