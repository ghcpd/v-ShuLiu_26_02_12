"""Tests for the add_autoindex feature.

These tests verify:
1. Functional correctness of add_autoindex
2. Engineering quality checks (CHANGELOG, docstring, type annotations)

All functional tests should FAIL before the feature is implemented
and PASS after correct implementation.
"""

import ast
import inspect
import os
import re
import unittest

import pytest

from prettytable import PrettyTable


# ---------------------------------------------------------------------------
# Functional tests
# ---------------------------------------------------------------------------


class TestAutoindexBasic(unittest.TestCase):
    """Basic add_autoindex functionality."""

    def _make_table(self):
        t = PrettyTable()
        t.field_names = ["City name", "Area", "Population", "Annual Rainfall"]
        t.add_row(["Adelaide", 1295, 1158259, 600.5])
        t.add_row(["Brisbane", 5905, 1857594, 1146.4])
        t.add_row(["Darwin", 112, 120900, 1714.7])
        t.add_row(["Hobart", 1357, 205556, 619.5])
        t.add_row(["Sydney", 2058, 4336374, 1214.8])
        t.add_row(["Melbourne", 1566, 3806092, 646.9])
        t.add_row(["Perth", 5386, 1554769, 869.4])
        return t

    def test_method_exists(self):
        """PrettyTable should expose an add_autoindex method."""
        t = PrettyTable()
        assert hasattr(t, "add_autoindex"), "add_autoindex method not found"
        assert callable(t.add_autoindex)

    def test_default_fieldname(self):
        """Default column header should be 'Index'."""
        t = self._make_table()
        t.add_autoindex()
        assert t.field_names[0] == "Index"

    def test_custom_fieldname(self):
        """Custom column header should be accepted via fieldname parameter."""
        t = self._make_table()
        t.add_autoindex(fieldname="Row #")
        assert t.field_names[0] == "Row #"

    def test_index_on_left(self):
        """Index column must appear as the first (leftmost) column."""
        t = self._make_table()
        original_fields = list(t.field_names)
        t.add_autoindex()
        assert t.field_names[0] == "Index"
        assert t.field_names[1:] == original_fields

    def test_index_values_are_1_based(self):
        """Index should start at 1 and increment by 1 for each row."""
        t = self._make_table()
        t.add_autoindex()
        output = t.get_string()
        # Check that index values 1 through 7 appear in the output
        for i in range(1, 8):
            assert f"| {i}" in output or f"|  {i}" in output or f"|   {i}" in output, \
                f"Index value {i} not found in table output"

    def test_equivalent_to_manual_index(self):
        """A table with add_autoindex should match a manually built indexed table."""
        t1 = self._make_table()
        t1.add_autoindex(fieldname="Test")

        t2 = PrettyTable()
        t2.field_names = ["Test", "City name", "Area", "Population", "Annual Rainfall"]
        t2.add_row([1, "Adelaide", 1295, 1158259, 600.5])
        t2.add_row([2, "Brisbane", 5905, 1857594, 1146.4])
        t2.add_row([3, "Darwin", 112, 120900, 1714.7])
        t2.add_row([4, "Hobart", 1357, 205556, 619.5])
        t2.add_row([5, "Sydney", 2058, 4336374, 1214.8])
        t2.add_row([6, "Melbourne", 1566, 3806092, 646.9])
        t2.add_row([7, "Perth", 5386, 1554769, 869.4])

        assert str(t1) == str(t2)

    def test_empty_table(self):
        """add_autoindex on an empty table (no rows) should not crash."""
        t = PrettyTable()
        t.field_names = ["A", "B"]
        t.add_autoindex()
        assert t.field_names[0] == "Index"
        # Table should still render without error
        str(t)

    def test_single_row(self):
        """add_autoindex with exactly one row should produce index = 1."""
        t = PrettyTable()
        t.field_names = ["X"]
        t.add_row(["hello"])
        t.add_autoindex()
        output = t.get_string()
        assert "1" in output

    def test_many_rows(self):
        """add_autoindex should handle a table with many rows."""
        t = PrettyTable()
        t.field_names = ["Val"]
        for i in range(100):
            t.add_row([f"item_{i}"])
        t.add_autoindex()
        output = t.get_string()
        # Check first and last index
        assert "1" in output
        assert "100" in output

    def test_field_count_increases_by_one(self):
        """After add_autoindex the field count should increase by exactly 1."""
        t = self._make_table()
        original_count = len(t.field_names)
        t.add_autoindex()
        assert len(t.field_names) == original_count + 1


# ---------------------------------------------------------------------------
# Engineering / quality-gate checks
# ---------------------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestChangelogUpdated(unittest.TestCase):
    """CHANGELOG should mention the new auto-index feature."""

    def test_changelog_mentions_autoindex(self):
        changelog_path = os.path.join(PROJECT_ROOT, "CHANGELOG.md")
        assert os.path.isfile(changelog_path), "CHANGELOG.md not found"
        with open(changelog_path, encoding="utf-8") as f:
            content = f.read().lower()
        assert "autoindex" in content or "auto_index" in content or "auto index" in content, \
            "CHANGELOG.md does not mention the auto-index feature"


class TestReadmeUpdated(unittest.TestCase):
    """README should document the new auto-index capability."""

    def test_readme_mentions_autoindex(self):
        readme_path = os.path.join(PROJECT_ROOT, "README.md")
        assert os.path.isfile(readme_path), "README.md not found"
        with open(readme_path, encoding="utf-8") as f:
            content = f.read().lower()
        assert "autoindex" in content or "auto_index" in content or "auto index" in content, \
            "README.md does not document the auto-index feature"


class TestDocstring(unittest.TestCase):
    """add_autoindex should have a docstring."""

    def test_add_autoindex_has_docstring(self):
        t = PrettyTable()
        method = getattr(t, "add_autoindex", None)
        assert method is not None, "add_autoindex method does not exist"
        doc = inspect.getdoc(method)
        assert doc is not None and len(doc.strip()) > 0, \
            "add_autoindex has no docstring"


class TestTypeAnnotations(unittest.TestCase):
    """add_autoindex should have type annotations on its signature."""

    def test_add_autoindex_has_type_annotations(self):
        src_path = os.path.join(PROJECT_ROOT, "src", "prettytable", "prettytable.py")
        assert os.path.isfile(src_path), "prettytable.py source not found"
        with open(src_path, encoding="utf-8") as f:
            source = f.read()

        tree = ast.parse(source)
        found = False
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name == "add_autoindex":
                    found = True
                    # Check for at least a return annotation or an annotated argument
                    has_annotations = (
                        node.returns is not None
                        or any(
                            arg.annotation is not None
                            for arg in node.args.args
                            if arg.arg != "self"
                        )
                    )
                    assert has_annotations, \
                        "add_autoindex lacks type annotations on parameters or return type"
                    break
        assert found, "add_autoindex function definition not found in source"


if __name__ == "__main__":
    unittest.main()
