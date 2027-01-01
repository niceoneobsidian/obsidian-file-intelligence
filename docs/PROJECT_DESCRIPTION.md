# Obsidian File Intelligence — Project Description

## Short description

Obsidian File Intelligence (OFI) is a local-first software system designed to help users discover, understand, analyze, and organize files through evidence-backed intelligence and human-governed actions.

## About the project

OFI addresses the growing difficulty of managing digital file collections across software projects, documents, downloads, research material, and other local workspaces. Traditional file organizers tend to rely on extensions, filenames, folder rules, or opaque automation. OFI is intended to go further: it will build a traceable understanding of what files exist, what they contain, how they relate, how they change, and where they belong.

The project begins with software-development environments because they provide a practical test domain with recognizable structures, manifests, source files, documentation, assets, generated artifacts, and dependency metadata.

OFI is local-first. Its core evidence acquisition and persistence capabilities are intended to work on the user's machine without requiring a cloud service. AI-assisted interpretation may be added as an optional layer, but source observations and deterministic findings must remain distinguishable from model-generated inferences.

## Product principles

1. **Evidence-first:** every finding should be traceable to the observation or source that supports it.
2. **Non-destructive discovery:** scanning and analysis must not modify source files.
3. **Identity-aware:** file identity, path, and content version are separate data concepts.
4. **Coverage transparency:** skipped paths, permission failures, and incomplete scans must be visible.
5. **Local-first operation:** local data should remain under user control.
6. **Governed execution:** filesystem changes require a preview, explicit authorization, and an auditable outcome.
7. **Modular engineering:** acquisition, persistence, deterministic analysis, AI interpretation, and action execution have separate responsibilities.

## Intended users and initial environment

The first test environment is software-development workspaces. The longer-term system may support broader file collections, subject to evidence quality, safety, and validation.

The initial interface is a command-line interface (CLI). Future interfaces may include editor integrations or desktop experiences, but these are not part of the current implementation.

## Current implementation status

The current prototype provides a read-only Python CLI that recursively inventories regular files, records basic metadata, calculates SHA-256 fingerprints, excludes symbolic links, and reports scan errors.

The following capabilities remain planned: persistent SQLite evidence storage, historical reconciliation, project detection, content extraction, relationship analysis, AI-assisted interpretation, and human-approved file operations.

## Non-goals for the initial slice

- Automatically moving, renaming, or deleting files.
- Running arbitrary shell commands.
- Uploading user file contents to a remote service.
- Claiming AI classifications as verified facts.
- Providing a production-ready desktop application.

## Success direction

OFI should become a dependable local file-intelligence system whose recommendations are explainable, whose evidence is preserved, whose limitations are visible, and whose actions remain under user control.
