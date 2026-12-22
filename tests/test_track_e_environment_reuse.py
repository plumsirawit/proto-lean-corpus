import pytest

from lean_corpus.common import digest, file_hash
from lean_corpus.track_e.environment_reuse import check_inventory


def test_environment_inventory_rechecks_bytes_and_unexpected_members(tmp_path):
    root = tmp_path / "library"
    root.mkdir()
    member = root / "Fixture.olean"
    member.write_bytes(b"fixture")
    expected = {"library/Fixture.olean": file_hash(member)}
    assert check_inventory(tmp_path, [root], expected, lambda: None) == {
        "library": digest(expected), "count": 1
    }
    member.write_bytes(b"changed")
    with pytest.raises(ValueError, match="inventory drift"):
        check_inventory(tmp_path, [root], expected, lambda: None)
    member.write_bytes(b"fixture")
    (root / "Unexpected.olean").write_bytes(b"extra")
    with pytest.raises(ValueError, match="inventory drift"):
        check_inventory(tmp_path, [root], expected, lambda: None)
