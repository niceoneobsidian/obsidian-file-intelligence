# OFI implementation baseline — first slice

## Outcome

Establish a small, testable Python foundation for local, read-only filesystem inventory. This slice proves basic acquisition and evidence-reporting behavior before adding persistence or higher-level intelligence.

## In scope

- Recursive directory traversal.
- Regular-file metadata: relative path, byte size, and modification time in nanoseconds.
- SHA-256 content fingerprint.
- Deterministic result ordering.
- Symlink exclusion and explicit traversal/read errors.
- JSON CLI output and automated tests.

## Out of scope

- File moves, renames, deletion, tagging, or other writes to scanned paths.
- SQLite or any persistent OFI database.
- Stable file identity, path history, deduplication decisions, or file relationships.
- Content parsing, project detection, semantic classification, or AI inference.
- Background monitoring, network access, cloud services, and desktop integration.

## Current module boundaries

- ofi.scanner: filesystem traversal, file hashing, immutable result records, and coverage status.
- ofi.cli: argument parsing and JSON presentation; no domain logic.
- tests: behavioral checks for metadata, deterministic ordering, symlink handling, invalid roots, FIFO handling, and CLI output.

## Evidence semantics

- FileRecord contains observed metadata and a content fingerprint for the read performed during this scan.
- A SHA-256 digest is a content fingerprint, not a permanent file identifier.
- ScanResult.completed is false when traversal or file-read errors were recorded.
- skipped_symlinks is a separate coverage disclosure. A scan can complete without errors while still skipping links.
- No inference or classification is produced in this slice.

## Known limitations

- The scan is not an atomic filesystem snapshot. Files can be created or removed during traversal.
- File stability is checked using device, inode, size, and modification time before and after hashing; this reduces but does not eliminate all filesystem race conditions.
- O_NOFOLLOW is used where supported by the host operating system.
- Permission and special-file behavior varies by operating system.
- The current scanner does not persist scan history or identify a file across renames.

## Next implementation boundary

The next slice should define the persistent evidence model and transactional SQLite repository. It should preserve the distinction between file identity, path observations, and content fingerprints, and make scan coverage first-class.
