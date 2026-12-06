import pytest

from delta_utils import __version__
from delta_utils.catalog_auditor import _quote_identifier


def test_package_version_is_major_release():
    assert __version__ == "2.0.0"


def test_identifier_is_quoted_and_escaped():
    assert _quote_identifier("sales`archive") == "`sales``archive`"


@pytest.mark.parametrize("value", ["", "\x00bad"])
def test_invalid_identifier_is_rejected(value):
    with pytest.raises(ValueError):
        _quote_identifier(value)