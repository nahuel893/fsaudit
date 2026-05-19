"""Data contracts for the scanner module."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Classification:
    """Value object written by Classifier."""

    category: str


@dataclass(frozen=True)
class Authorship:
    """Value object written by AuthorEnricher."""

    author: str | None


@dataclass(frozen=True)
class HashInfo:
    """Stub — placeholder for future HashEnricher. Fields TBD."""


@dataclass(frozen=True)
class MimeInfo:
    """Stub — placeholder for future MimeEnricher. Fields TBD."""


@dataclass(frozen=True)
class FileRecord:
    """Immutable record representing a single scanned file.

    All 11 scanner-owned fields match PRD section 8.1.
    Classifier and enricher output is stored in the four optional composition
    slots. Permanent property shims (``category``, ``author``) preserve the
    original flat-access public API for all consumers.
    """

    # --- Scanner-owned fields (unchanged) ---
    path: Path
    name: str
    extension: str  # lowercase, empty string if none
    size_bytes: int
    mtime: datetime
    creation_time: datetime  # OS-aware via get_creation_time_safe()
    atime: datetime
    depth: int  # relative to scan root
    is_hidden: bool
    permissions: Optional[str]  # octal string e.g. "755", None on Windows
    parent_dir: str = ""  # str(path.parent)

    # --- Enrichment slots ---
    classification: Classification | None = None
    authorship: Authorship | None = None
    hashing: HashInfo | None = None
    mime: MimeInfo | None = None

    # --- Permanent public-API shims ---
    @property
    def category(self) -> str:
        """Return classification.category, or 'Unclassified' if unset."""
        return self.classification.category if self.classification else "Unclassified"

    @property
    def author(self) -> str | None:
        """Return authorship.author, or None if unset."""
        return self.authorship.author if self.authorship else None


@dataclass(frozen=True)
class DirectoryRecord:
    """Immutable record representing a scanned directory (typically empty ones)."""

    path: Path
    depth: int
    is_hidden: bool


@dataclass(frozen=True)
class ScanResult:
    """Container holding the complete output of a filesystem scan."""

    files: list[FileRecord]
    directories: list[DirectoryRecord]
    root_path: Path  # scan root for reference
    errors: list[str] = field(default_factory=list)  # PermissionError paths
