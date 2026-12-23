import pytest

from lean_corpus.common import digest, file_hash
from lean_corpus.track_e.environment_reuse import check_inventory, check_inventory_scandir


@pytest.mark.parametrize("check", [check_inventory, check_inventory_scandir])
def test_environment_inventory_rechecks_bytes_and_unexpected_members(tmp_path, check):
    root = tmp_path / "library"
    root.mkdir()
    member = root / "Fixture.olean"
    member.write_bytes(b"fixture")
    expected = {"library/Fixture.olean": file_hash(member)}
    assert check(tmp_path, [root], expected, lambda: None) == {
        "library": digest(expected), "count": 1
    }
    member.write_bytes(b"changed")
    with pytest.raises(ValueError, match="inventory drift"):
        check(tmp_path, [root], expected, lambda: None)
    member.write_bytes(b"fixture")
    (root / "Unexpected.olean").write_bytes(b"extra")
    with pytest.raises(ValueError, match="inventory drift"):
        check(tmp_path, [root], expected, lambda: None)


@pytest.mark.parametrize("reuse_buffer", [False, True])
def test_scandir_exact_nested_inventory_and_symlinks(tmp_path, reuse_buffer):
    root = tmp_path / "library"
    child = root / ".nested"
    child.mkdir(parents=True)
    member = child / "Fixture.olean"
    member.write_bytes(b"fixture" * 200000)
    (root / "file-link").symlink_to(member)
    (root / "dir-link").symlink_to(child, target_is_directory=True)
    expected = {"library/.nested/Fixture.olean": file_hash(member)}
    opts = dict(reuse_buffer=reuse_buffer)
    assert check_inventory_scandir(tmp_path, [root], expected, lambda: None, **opts) == check_inventory(
        tmp_path, [root], expected, lambda: None
    )
    with pytest.raises(ValueError, match="overlapping environment roots"):
        check_inventory_scandir(tmp_path, [root, child], expected, lambda: None, **opts)
    member.unlink()
    with pytest.raises(ValueError, match="inventory drift"):
        check_inventory_scandir(tmp_path, [root], expected, lambda: None, **opts)
