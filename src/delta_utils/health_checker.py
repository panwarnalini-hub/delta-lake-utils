from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List, Any, Optional

if TYPE_CHECKING:
    from pyspark.sql import SparkSession
from dataclasses import dataclass
from enum import Enum


class HealthStatus(Enum):
    HEALTHY = "HEALTHY"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


@dataclass
class HealthIssue:
    severity: HealthStatus
    category: str
    message: str
    recommendation: str
    metric_value: Any


class DeltaHealthChecker:
    """Comprehensive Delta Lake table health diagnostics"""
    
    SMALL_FILE_THRESHOLD_MB = 10
    SMALL_FILE_COUNT_WARNING = 100
    SMALL_FILE_COUNT_CRITICAL = 500
    
    def __init__(self, spark: SparkSession, verbose: bool = True):
        self.spark = spark
        self.verbose = verbose
    
    def check_table(self, table_path: str) -> Dict[str, Any]:
        """Run comprehensive health check"""
        issues = []
        
        # Check small files
        small_files_issue = self._check_small_files(table_path)
        if small_files_issue:
            issues.append(small_files_issue)
        
        # Calculate overall status
        if not issues:
            overall_status = HealthStatus.HEALTHY
            score = 100
        elif any(i.severity == HealthStatus.CRITICAL for i in issues):
            overall_status = HealthStatus.CRITICAL
            score = 30
        else:
            overall_status = HealthStatus.WARNING
            score = 60
        
        return {
            'overall_status': overall_status,
            'score': score,
            'issues': issues,
            'num_issues': len(issues),
            'table_path': table_path
        }
    
    def _check_small_files(self, table_path: str) -> Optional[HealthIssue]:
        """Flag small-file risk using aggregate Delta transaction metadata.

        Exact per-file sizes are not exposed by DESCRIBE DETAIL. This check therefore
        reports an average-size heuristic and never claims an exact small-file count.
        """
        try:
            from delta.tables import DeltaTable

            detail = DeltaTable.forPath(self.spark, table_path).detail().collect()[0].asDict(recursive=True)
            total_files = int(detail.get("numFiles", 0) or 0)
            total_bytes = int(detail.get("sizeInBytes", 0) or 0)
            average_mb = (
                total_bytes / total_files / (1024 * 1024) if total_files else 0.0
            )
            if average_mb >= self.SMALL_FILE_THRESHOLD_MB:
                return None

            if total_files >= self.SMALL_FILE_COUNT_CRITICAL:
                severity = HealthStatus.CRITICAL
                recommendation = "Review file layout and run an approved OPTIMIZE operation"
            elif total_files >= self.SMALL_FILE_COUNT_WARNING:
                severity = HealthStatus.WARNING
                recommendation = "Review file layout; consider an approved OPTIMIZE operation"
            else:
                return None

            return HealthIssue(
                severity=severity,
                category="Small-file risk",
                message=(
                    f"{total_files:,} data files with average size {average_mb:.2f}MB "
                    f"(heuristic threshold: {self.SMALL_FILE_THRESHOLD_MB}MB)"
                ),
                recommendation=recommendation,
                metric_value={"num_files": total_files, "average_file_size_mb": average_mb},
            )
        except Exception as e:
            if self.verbose:
                print(f"Error checking small files: {str(e)}")
            return None

    def print_report(self, health_report: Dict[str, Any]):
        """Print formatted health report"""
        print("\n" + "=" * 70)
        print("DELTA TABLE HEALTH REPORT")
        print("=" * 70)
        print(f"Table: {health_report['table_path']}")
        print(f"Overall Status: {health_report['overall_status'].value}")
        print(f"Health Score: {health_report['score']}/100")
        print("=" * 70)
        
        if not health_report['issues']:
            print("\nNo issues detected. Table is healthy.")
        else:
            print(f"\nIssues Found: {health_report['num_issues']}\n")
            for i, issue in enumerate(health_report['issues'], 1):
                print(f"{i}. [{issue.severity.value}] {issue.category}")
                print(f"   Problem: {issue.message}")
                print(f"   Fix: {issue.recommendation}\n")
