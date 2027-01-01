# Obsidian File Intelligence (OFI)

**A local-first file intelligence system for discovering, understanding, and organizing digital files through evidence-backed analysis and governed actions.**

OFI is an independent software project designed to help users understand complex local file collections—starting with software-development workspaces—without treating file organization as a blind move-and-rename task.

> **Current status: early implementation prototype.** The initial CLI provides read-only filesystem inventory and SHA-256 fingerprints. Persistent evidence storage, project detection, content intelligence, AI-assisted analysis, and governed file operations are planned capabilities, not yet implemented.

## Project goals

- Build a local-first, privacy-conscious file intelligence foundation.
- Inventory files and preserve the provenance of observations.
- Distinguish file identity, file paths, and content fingerprints.
- Detect software projects and understand their structures.
- Surface duplicates, relationships, changes, and organizational opportunities.
- Use AI as an interpretation layer over preserved evidence—not as an authority for source facts.
- Require explicit authorization before any operation that changes user files.

## Current implementation

The first implementation slice includes a Python 3.12+ package, recursive read-only directory inventory, basic file metadata, SHA-256 fingerprints, deterministic scan ordering, symbolic-link exclusion, explicit traversal/read error reporting, JSON CLI output, and automated tests.

The scanner does not move, rename, delete, or modify scanned files.

## Quick start

Create and activate a virtual environment:

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -e .

Scan a directory:

    python -m ofi scan /path/to/directory

Run tests:

    python -m pip install pytest
    pytest -q

The scan command writes a JSON inventory to standard output. Exit code 0 indicates that no traversal or read errors were recorded. Exit code 2 indicates an invalid root or an incomplete scan.

## Architecture direction

1. **Evidence acquisition** — safe scanning, metadata collection, fingerprints, and coverage reporting.
2. **Evidence persistence** — transactional SQLite storage for scans, file identities, path observations, and content fingerprints.
3. **Project intelligence** — deterministic project detection, content extraction, and file relationship analysis.
4. **Analytical intelligence** — duplicate analysis, change detection, classification, and evidence-backed recommendations.
5. **Governed actions** — proposed organization plans with explicit human authorization before filesystem changes.

See docs/architecture/first-slice.md and docs/PROJECT_DESCRIPTION.md.

## Safety and design principles

- **Read-only by default:** discovery must not mutate the source filesystem.
- **Evidence before inference:** preserve observed facts separately from classifications and AI-generated interpretations.
- **Honest coverage:** disclose skipped entries and errors; do not imply a complete inventory when coverage is limited.
- **No implicit shell execution:** file paths and metadata must not become shell commands.
- **Local-first:** no cloud dependency is required for the initial scanner.
- **Human authorization:** future move, rename, or delete operations must be previewed and explicitly approved.
- **Traceability:** retain source paths, scan context, timestamps, and the basis for derived findings.

## Current limitations

This prototype does not yet provide SQLite persistence, historical scan reconciliation, stable file identity, path history, project detection, content extraction, semantic classification, AI analysis, relationship graphs, background monitoring, desktop integration, or a governed file-operation engine.

The scanner is not an atomic filesystem snapshot. Files and directories can change while traversal is in progress. Its before/after metadata checks reduce some risks but do not eliminate all filesystem race conditions.

## Repository

Source of truth: https://github.com/niceoneobsidian/obsidian-file-intelligence

## License

Licensed under the Apache License, Version 2.0. See LICENSE.
