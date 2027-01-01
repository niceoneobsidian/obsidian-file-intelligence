import hashlib
import os
from pathlib import Path

import pytest

from ofi.scanner import ScanError, scan_directory


def test_scan_records_file_metadata_and_sha256(tmp_path: Path) -> None:
    source = tmp_path / "notes.txt"
    content = b"OFI evidence-first inventory\n"
    source.write_bytes(content)

    result = scan_directory(tmp_path)

    assert result.root == tmp_path.resolve()
    assert result.files_scanned == 1
    assert result.errors == ()
    record = result.files[0]
    assert record.relative_path == "notes.txt"
    assert record.size_bytes == len(content)
    assert record.sha256 == hashlib.sha256(content).hexdigest()


def test_scan_is_deterministically_sorted(tmp_path: Path) -> None:
    (tmp_path / "z.txt").write_text("z")
    (tmp_path / "a.txt").write_text("a")

    result = scan_directory(tmp_path)

    assert [item.relative_path for item in result.files] == ["a.txt", "z.txt"]


def test_scan_does_not_follow_or_hash_symlinks(tmp_path: Path) -> None:
    outside = tmp_path.parent / f"{tmp_path.name}-outside.txt"
    outside.write_text("outside")
    link = tmp_path / "outside-link.txt"
    try:
        link.symlink_to(outside)
    except OSError as exc:
        pytest.skip(f"symlinks unavailable: {exc}")

    result = scan_directory(tmp_path)

    assert result.files == ()
    assert len(result.skipped_symlinks) == 1
    assert result.skipped_symlinks[0] == "outside-link.txt"


def test_scan_rejects_non_directory_root(tmp_path: Path) -> None:
    file_path = tmp_path / "file.txt"
    file_path.write_text("not a directory")

    with pytest.raises(ScanError, match="not a directory"):
        scan_directory(file_path)


def test_scan_reports_empty_directory_as_complete(tmp_path: Path) -> None:
    result = scan_directory(tmp_path)

    assert result.files == ()
    assert result.files_scanned == 0
    assert result.errors == ()
    assert result.completed is True


def test_scan_includes_nested_regular_files(tmp_path: Path) -> None:
    nested = tmp_path / "project" / "src"
    nested.mkdir(parents=True)
    (nested / "main.py").write_text("print('hello')\n")

    result = scan_directory(tmp_path)

    assert [item.relative_path for item in result.files] == ["project/src/main.py"]


def test_scan_rejects_missing_root(tmp_path: Path) -> None:
    with pytest.raises(ScanError, match="does not exist"):
        scan_directory(tmp_path / "missing")


def test_scan_rejects_symlink_root(tmp_path: Path) -> None:
    actual = tmp_path / "actual"
    actual.mkdir()
    alias = tmp_path / "alias"
    try:
        alias.symlink_to(actual, target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"symlinks unavailable: {exc}")

    with pytest.raises(ScanError, match="must not be a symlink"):
        scan_directory(alias)


def test_scan_does_not_block_on_fifo(tmp_path: Path) -> None:
    if not hasattr(os, "mkfifo"):
        pytest.skip("named pipes are unavailable")
    fifo = tmp_path / "named-pipe"
    os.mkfifo(fifo)

    result = scan_directory(tmp_path)

    assert result.files == ()
    assert len(result.errors) == 1
    assert result.errors[0].relative_path == "named-pipe"
