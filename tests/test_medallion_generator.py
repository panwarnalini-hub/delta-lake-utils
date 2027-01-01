"""Verify generated bronze code preserves literal input and destination paths."""

import ast
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from delta_utils import MedallionGenerator


class TestMedallionGenerator(unittest.TestCase):
    def test_generated_bronze_preserves_literals(self):
        cases = [
            ("/mnt/source/orders", "/mnt/delta", "json"),
            (r"C:\new\raw\orders", r"C:\tables", "parquet"),
            ('/mnt/source/"daily"\norders', "/mnt/delta/客户", 'custom"format'),
        ]
        for source_path, base_path, source_format in cases:
            with self.subTest(source_path=source_path), TemporaryDirectory() as tmp:
                generator = MedallionGenerator(base_path)
                output = generator.generate_layer(
                    "orders",
                    "bronze",
                    source_path=source_path,
                    source_format=source_format,
                    output_dir=tmp,
                )
                code = Path(output).read_text(encoding="utf-8")
                compile(code, output, "exec")
                module = ast.parse(code)
                assignments = {
                    node.targets[0].id: node.value
                    for node in module.body
                    if isinstance(node, ast.Assign)
                    and isinstance(node.targets[0], ast.Name)
                }
                self.assertEqual(ast.literal_eval(assignments["source_path"]), source_path)
                self.assertEqual(
                    ast.literal_eval(assignments["bronze_path"]),
                    f"{base_path}/bronze/orders",
                )
                self.assertEqual(
                    ast.literal_eval(assignments["df"].func.value.args[0]),
                    source_format,
                )
