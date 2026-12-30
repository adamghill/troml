import pytest
from packaging.specifiers import SpecifierSet

from troml.requirements import is_version_supported


@pytest.mark.parametrize(
    ("specifier", "version", "expected"),
    [
        ("", "3.9", True),
        (">=3.9.7", "3.9", True),
        (">=3.9.7", "3.8", False),
        (">3.9", "3.9", True),
        ("<3.14", "3.14", False),
        ("<3.14.2", "3.14", True),
        ("!=3.9.0", "3.9", True),
        ("!=3.9.*", "3.9", False),
        ("==3.9.4", "3.9", True),
        ("==3.9.4", "3.10", False),
        ("~=5.1", "5.2", True),
        ("~=5.1.1", "5.2", False),
        # Major versions
        (">=3.13", "3", True),
        (">=3.13", "2", False),
        (">=5.1", "4", False),
        (">=4.2,!=5.0.*,<5.3", "5", True),
        ("<6", "6", False),
    ],
)
def test_is_version_supported(specifier, version, expected):
    assert is_version_supported(SpecifierSet(specifier), version) is expected
