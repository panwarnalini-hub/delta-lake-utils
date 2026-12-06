from __future__ import annotations

from typing import TYPE_CHECKING
import pandas as pd

if TYPE_CHECKING:
    from pyspark.sql import SparkSession


def _quote_identifier(value: str) -> str:
    if not value or chr(0) in value:
        raise ValueError("SQL identifier must be non-empty and cannot contain NUL.")
    return chr(96) + value.replace(chr(96), chr(96) * 2) + chr(96)


class CatalogAuditor:
    """Audit Unity Catalog permissions"""
    
    def __init__(self, spark: SparkSession):
        self.spark = spark
    
    def list_catalogs(self) -> pd.DataFrame:
        """List all catalogs"""
        return self.spark.sql("SHOW CATALOGS").toPandas()
    
    def list_schemas(self, catalog: str) -> pd.DataFrame:
        """List schemas in a catalog"""
        return self.spark.sql(f"SHOW SCHEMAS IN {_quote_identifier(catalog)}").toPandas()
    
    def get_table_permissions(
        self, 
        catalog: str, 
        schema: str, 
        table: str
    ) -> pd.DataFrame:
        """Get permissions for a table"""
        try:
            return self.spark.sql(
                f"SHOW GRANTS ON TABLE {_quote_identifier(catalog)}.{_quote_identifier(schema)}.{_quote_identifier(table)}"
            ).toPandas()
        except Exception as e:
            print(f"Error getting permissions: {str(e)}")
            return pd.DataFrame()
