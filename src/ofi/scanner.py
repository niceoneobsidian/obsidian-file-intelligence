"""Read-only, deterministic filesystem inventory primitives."""

from __future__ import annotations

import hashlib
import os
import stat
from dataclasses import dataclass
from pathlib import Path


class ScanError(ValueError):
    """Raised when a requested scan root cannot be scanned."""


@dataclass(frozen=True, slots=True)
class FileRecord:
    """Observed metadata and content fingerprint for one regular file."""

    relative_path: str
    size_bytes: int
    modified_time_ns: int
    sha256: str


@dataclass(frozen=True, slots=True)
class ScanIssue:
    """A path that could not be inventoried, with a stable reason."""

    relative_path: str
    reason: str


@dataclass(frozen=True, slots=True)
class ScanResult:
    """Inventory results and explicit coverage limitations for one scan."""

    root: Path
    files: tuple[FileRecord, ...]
    skipped_symlinks: tuple[str, ...]
    errors: tuple[ScanIssue, ...]

    @property
    def files_scanned(self) -> int:
        return len(self.files)

    @property
    def completed(self) -> bool:
        return not self.errors


def _hash_regular_file(path: Path) -> tuple[int, int, str]:
    """Hash a regular file without following a final-component symlink."""

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(path, flags)
    try:
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise OSError("not a regular file")

        digest = hashlib.sha256()
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)

        after = os.fstat(descriptor)
        stable_before = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        stable_after = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
        if stable_before != stable_after:
            raise OSError("file changed while it was being read")
        return after.st_size, after.st_mtime_ns, digest.hexdigest()
    finally:
        os.close(descriptor)


def scan_directory(root: str | os.PathLike[str]) -> ScanResult:
    """Inventory regular files below root without following symlinks.

    Paths are returned relative to the resolved scan root. Any traversal or
    read error is retained in errors and makes completed false. The scanner
    never writes to the scanned filesystem.
    """

    requested_root = Path(root).expanduser()
    if not requested_root.exists():
        raise ScanError(f"scan root does not exist: {requested_root}")
    if requested_root.is_symlink():
        raise ScanError("scan root must not be a symlink")
    if not requested_root.is_dir():
        raise ScanError(f"scan root is not a directory: {requested_root}")

    resolved_root = requested_root.resolve(strict=True)
    records: list[FileRecord] = []
    skipped_symlinks: list[str] = []
    errors: list[ScanIssue] = []

    def on_walk_error(error: OSError) -> None:
        raw_path = Path(error.filename) if error.filename else resolved_root
        try:
            relative = raw_path.relative_to(resolved_root).as_posix()
        except ValueError:
            relative = "."
        errors.append(ScanIssue(relative, error.strerror or error.__class__.__name__))

    for current, directory_names, file_names in os.walk(
        resolved_root, topdown=True, followlinks=False, onerror=on_walk_error
    ):
        current_path = Path(current)
        retained_directories: list[str] = []
        for name in sorted(directory_names):
            candidate = current_path / name
            relative = candidate.relative_to(resolved_root).as_posix()
            try:
                if candidate.is_symlink():
                    skipped_symlinks.append(relative)
                else:
                    retained_directories.append(name)
            except OSError as exc:
                errors.append(ScanIssue(relative, exc.strerror or exc.__class__.__name__))
        directory_names[:] = retained_directories

        for name in sorted(file_names):
            candidate = current_path / name
            relative = candidate.relative_to(resolved_root).as_posix()
            try:
                if candidate.is_symlink():
                    skipped_symlinks.append(relative)
                    continue
                size, modified_time_ns, digest = _hash_regular_file(candidate)
                records.append(FileRecord(relative, size, modified_time_ns, digest))
            except OSError as exc:
                errors.append(ScanIssue(relative, exc.strerror or str(exc)))

    records.sort(key=lambda item: item.relative_path)
    return ScanResult(
        root=resolved_root,
        files=tuple(records),
        skipped_symlinks=tuple(sorted(skipped_symlinks)),
        errors=tuple(sorted(errors, key=lambda item: item.relative_path)),
    )
