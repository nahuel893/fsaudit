"""Tests for data models (FileRecord, DirectoryRecord, ScanResult, AnalysisResult)."""

import dataclasses
from datetime import datetime
from pathlib import Path

import pytest

from fsaudit.analyzer.metrics import AnalysisResult
from fsaudit.scanner.models import (
    Authorship,
    Classification,
    DirectoryRecord,
    FileRecord,
    HashInfo,
    MimeInfo,
    ScanResult,
)


# ---------------------------------------------------------------------------
# T01: New frozen dataclasses — Classification, Authorship, HashInfo, MimeInfo
# ---------------------------------------------------------------------------

class TestCompositionTypes:
    """R1, R13, S7 — New value object types."""

    def test_classification_importable(self) -> None:
        """Classification is importable from fsaudit.scanner.models."""
        from fsaudit.scanner.models import Classification
        assert Classification is not None

    def test_authorship_importable(self) -> None:
        """Authorship is importable from fsaudit.scanner.models."""
        from fsaudit.scanner.models import Authorship
        assert Authorship is not None

    def test_hashinfo_importable(self) -> None:
        """HashInfo is importable from fsaudit.scanner.models."""
        from fsaudit.scanner.models import HashInfo
        assert HashInfo is not None

    def test_mimeinfo_importable(self) -> None:
        """MimeInfo is importable from fsaudit.scanner.models."""
        from fsaudit.scanner.models import MimeInfo
        assert MimeInfo is not None

    def test_classification_is_frozen_dataclass(self) -> None:
        """Classification is a frozen dataclass."""
        from fsaudit.scanner.models import Classification
        c = Classification(category="Codigo")
        assert dataclasses.is_dataclass(c)
        with pytest.raises(dataclasses.FrozenInstanceError):
            c.category = "other"  # type: ignore[misc]

    def test_authorship_is_frozen_dataclass(self) -> None:
        """Authorship is a frozen dataclass."""
        from fsaudit.scanner.models import Authorship
        a = Authorship(author="Alice")
        assert dataclasses.is_dataclass(a)
        with pytest.raises(dataclasses.FrozenInstanceError):
            a.author = "Eve"  # type: ignore[misc]

    def test_hashinfo_is_frozen_dataclass(self) -> None:
        """HashInfo is a frozen dataclass (empty stub)."""
        from fsaudit.scanner.models import HashInfo
        h = HashInfo()
        assert dataclasses.is_dataclass(h)

    def test_mimeinfo_is_frozen_dataclass(self) -> None:
        """MimeInfo is a frozen dataclass (empty stub)."""
        from fsaudit.scanner.models import MimeInfo
        m = MimeInfo()
        assert dataclasses.is_dataclass(m)

    def test_classification_is_hashable(self) -> None:
        """Classification instances are hashable (required for frozen=True)."""
        from fsaudit.scanner.models import Classification
        c = Classification(category="Codigo")
        assert hash(c) is not None
        s = {c}
        assert len(s) == 1

    def test_authorship_is_hashable(self) -> None:
        """Authorship instances are hashable."""
        from fsaudit.scanner.models import Authorship
        a = Authorship(author="Alice")
        assert hash(a) is not None

    def test_hashinfo_constructs_without_args(self) -> None:
        """HashInfo() constructs without arguments (empty stub)."""
        from fsaudit.scanner.models import HashInfo
        h = HashInfo()
        assert h is not None

    def test_mimeinfo_constructs_without_args(self) -> None:
        """MimeInfo() constructs without arguments (empty stub)."""
        from fsaudit.scanner.models import MimeInfo
        m = MimeInfo()
        assert m is not None

    def test_hashinfo_is_hashable(self) -> None:
        """HashInfo instances are hashable."""
        from fsaudit.scanner.models import HashInfo
        h = HashInfo()
        assert hash(h) is not None

    def test_mimeinfo_is_hashable(self) -> None:
        """MimeInfo instances are hashable."""
        from fsaudit.scanner.models import MimeInfo
        m = MimeInfo()
        assert hash(m) is not None


# ---------------------------------------------------------------------------
# T02: Optional enrichment slots on FileRecord
# ---------------------------------------------------------------------------

class TestFileRecordEnrichmentSlots:
    """R2, R13, S6 — FileRecord has four optional enrichment slots."""

    def _make_minimal_record(self) -> "FileRecord":
        return FileRecord(
            path=Path("/tmp/file.txt"),
            name="file.txt",
            extension=".txt",
            size_bytes=0,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions=None,
        )

    def test_classification_slot_defaults_to_none(self) -> None:
        """FileRecord.classification defaults to None when not provided."""
        r = self._make_minimal_record()
        assert r.classification is None

    def test_authorship_slot_defaults_to_none(self) -> None:
        """FileRecord.authorship defaults to None when not provided."""
        r = self._make_minimal_record()
        assert r.authorship is None

    def test_hashing_slot_defaults_to_none(self) -> None:
        """FileRecord.hashing defaults to None when not provided."""
        r = self._make_minimal_record()
        assert r.hashing is None

    def test_mime_slot_defaults_to_none(self) -> None:
        """FileRecord.mime defaults to None when not provided."""
        r = self._make_minimal_record()
        assert r.mime is None

    def test_classification_slot_accepts_classification_object(self) -> None:
        """FileRecord can be constructed with classification=Classification(...)."""
        from fsaudit.scanner.models import Classification
        c = Classification(category="Codigo")
        r = FileRecord(
            path=Path("/tmp/script.py"),
            name="script.py",
            extension=".py",
            size_bytes=100,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions="644",
            classification=c,
        )
        assert r.classification == Classification(category="Codigo")
        assert r.classification is c

    def test_authorship_slot_accepts_authorship_object(self) -> None:
        """FileRecord can be constructed with authorship=Authorship(...)."""
        from fsaudit.scanner.models import Authorship
        a = Authorship(author="Alice")
        r = FileRecord(
            path=Path("/tmp/doc.docx"),
            name="doc.docx",
            extension=".docx",
            size_bytes=200,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions="644",
            authorship=a,
        )
        assert r.authorship == Authorship(author="Alice")

    def test_hashing_slot_accepts_hashinfo_object(self) -> None:
        """FileRecord can be constructed with hashing=HashInfo()."""
        from fsaudit.scanner.models import HashInfo
        h = HashInfo()
        r = FileRecord(
            path=Path("/tmp/file.txt"),
            name="file.txt",
            extension=".txt",
            size_bytes=0,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions=None,
            hashing=h,
        )
        assert r.hashing == HashInfo()

    def test_mime_slot_accepts_mimeinfo_object(self) -> None:
        """FileRecord can be constructed with mime=MimeInfo()."""
        from fsaudit.scanner.models import MimeInfo
        m = MimeInfo()
        r = FileRecord(
            path=Path("/tmp/file.txt"),
            name="file.txt",
            extension=".txt",
            size_bytes=0,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions=None,
            mime=m,
        )
        assert r.mime == MimeInfo()


# ---------------------------------------------------------------------------
# T03: Property shims — category and author via nested slots
# ---------------------------------------------------------------------------

class TestPropertyShims:
    """R2, R3, R10, R11, S3, S8, S9 — category/author as property shims."""

    def _make_record_no_classification(self) -> "FileRecord":
        return FileRecord(
            path=Path("/tmp/file.txt"),
            name="file.txt",
            extension=".txt",
            size_bytes=0,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions=None,
        )

    def test_category_returns_unclassified_when_classification_is_none(self) -> None:
        """S3: category shim returns 'Unclassified' when classification=None."""
        from fsaudit.scanner.models import Classification
        r = self._make_record_no_classification()
        assert r.category == "Unclassified"

    def test_category_returns_nested_value_when_classification_set(self) -> None:
        """S3: category shim returns classification.category when set."""
        from fsaudit.scanner.models import Classification
        r = FileRecord(
            path=Path("/tmp/script.py"),
            name="script.py",
            extension=".py",
            size_bytes=100,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions="644",
            classification=Classification(category="Codigo"),
        )
        assert r.category == "Codigo"

    def test_author_returns_none_when_authorship_is_none(self) -> None:
        """S3: author shim returns None when authorship=None."""
        r = self._make_record_no_classification()
        assert r.author is None

    def test_author_returns_nested_value_when_authorship_set(self) -> None:
        """S3: author shim returns authorship.author when set."""
        from fsaudit.scanner.models import Authorship
        r = FileRecord(
            path=Path("/tmp/doc.docx"),
            name="doc.docx",
            extension=".docx",
            size_bytes=200,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions="644",
            authorship=Authorship(author="Alice"),
        )
        assert r.author == "Alice"

    def test_category_assignment_raises_attribute_error(self) -> None:
        """S9: assigning to category (property) raises AttributeError, not FrozenInstanceError."""
        r = self._make_record_no_classification()
        with pytest.raises(AttributeError):
            r.category = "Other"  # type: ignore[misc]

    def test_author_assignment_raises_attribute_error(self) -> None:
        """Assigning to author (property) raises AttributeError."""
        r = self._make_record_no_classification()
        with pytest.raises(AttributeError):
            r.author = "Eve"  # type: ignore[misc]

    def test_filerecord_category_kwarg_raises_type_error(self) -> None:
        """S9: constructing FileRecord with category=... raises TypeError."""
        with pytest.raises(TypeError):
            FileRecord(  # type: ignore[call-arg]
                path=Path("/tmp/file.txt"),
                name="file.txt",
                extension=".txt",
                size_bytes=0,
                mtime=datetime(2025, 1, 1),
                creation_time=datetime(2025, 1, 1),
                atime=datetime(2025, 1, 1),
                depth=0,
                is_hidden=False,
                permissions=None,
                category="SomeCategory",
            )

    def test_filerecord_author_kwarg_raises_type_error(self) -> None:
        """S9: constructing FileRecord with author=... raises TypeError."""
        with pytest.raises(TypeError):
            FileRecord(  # type: ignore[call-arg]
                path=Path("/tmp/file.txt"),
                name="file.txt",
                extension=".txt",
                size_bytes=0,
                mtime=datetime(2025, 1, 1),
                creation_time=datetime(2025, 1, 1),
                atime=datetime(2025, 1, 1),
                depth=0,
                is_hidden=False,
                permissions=None,
                author="Bob",
            )

    def test_asdict_has_no_top_level_category_key(self) -> None:
        """S4/R6: asdict() does not include a top-level 'category' key."""
        import dataclasses
        from fsaudit.scanner.models import Classification
        r = FileRecord(
            path=Path("/tmp/script.py"),
            name="script.py",
            extension=".py",
            size_bytes=100,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions="644",
            classification=Classification(category="Codigo"),
        )
        d = dataclasses.asdict(r)
        assert "category" not in d
        assert "author" not in d
        assert d["classification"] == {"category": "Codigo"}
        assert d["authorship"] is None
        assert d["hashing"] is None
        assert d["mime"] is None


# ---------------------------------------------------------------------------
# FileRecord
# ---------------------------------------------------------------------------

class TestFileRecord:
    """REQ-MOD-01: FileRecord dataclass."""

    def test_creation_happy_path(self, sample_file_record: FileRecord) -> None:
        """MOD-01a: All 12 fields accessible as typed attributes."""
        rec = sample_file_record
        assert rec.path == Path("/tmp/project/readme.md")
        assert rec.name == "readme.md"
        assert rec.extension == ".md"
        assert rec.size_bytes == 1024
        assert isinstance(rec.mtime, datetime)
        assert isinstance(rec.creation_time, datetime)
        assert isinstance(rec.atime, datetime)
        assert rec.depth == 1
        assert rec.is_hidden is False
        assert rec.permissions == "644"
        assert rec.category == "Codigo"
        assert rec.parent_dir == "/tmp/project"

    def test_immutability(self, sample_file_record: FileRecord) -> None:
        """MOD-01b: Frozen instance raises FrozenInstanceError on assignment."""
        with pytest.raises(dataclasses.FrozenInstanceError):
            sample_file_record.name = "other.txt"  # type: ignore[misc]

    def test_no_extension(self) -> None:
        """MOD-01c: File with no extension gets empty string."""
        rec = FileRecord(
            path=Path("/tmp/Makefile"),
            name="Makefile",
            extension="",
            size_bytes=0,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions="755",
        )
        assert rec.extension == ""

    def test_none_permissions(self) -> None:
        """MOD-01d: Windows scenario — permissions is None."""
        rec = FileRecord(
            path=Path("C:/Users/test/file.txt"),
            name="file.txt",
            extension=".txt",
            size_bytes=100,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions=None,
        )
        assert rec.permissions is None

    def test_default_category_is_unclassified(self) -> None:
        """Category defaults to 'Unclassified' when not provided."""
        rec = FileRecord(
            path=Path("/tmp/file.txt"),
            name="file.txt",
            extension=".txt",
            size_bytes=0,
            mtime=datetime(2025, 1, 1),
            creation_time=datetime(2025, 1, 1),
            atime=datetime(2025, 1, 1),
            depth=0,
            is_hidden=False,
            permissions=None,
        )
        assert rec.category == "Unclassified"

    def test_file_record_author_default_none(self) -> None:
        """author shim returns None when authorship slot is not provided."""
        rec = FileRecord(
            path=Path("/tmp/project/readme.md"),
            name="readme.md",
            extension=".md",
            size_bytes=1024,
            mtime=datetime(2025, 1, 15, 10, 30, 0),
            creation_time=datetime(2025, 1, 10, 8, 0, 0),
            atime=datetime(2025, 1, 20, 14, 0, 0),
            depth=1,
            is_hidden=False,
            permissions="644",
            classification=Classification(category="Codigo"),
            parent_dir="/tmp/project",
        )
        assert rec.author is None

    def test_file_record_author_explicit(self) -> None:
        """author shim returns authorship.author when authorship slot is set."""
        rec = FileRecord(
            path=Path("/tmp/project/readme.md"),
            name="readme.md",
            extension=".md",
            size_bytes=1024,
            mtime=datetime(2025, 1, 15, 10, 30, 0),
            creation_time=datetime(2025, 1, 10, 8, 0, 0),
            atime=datetime(2025, 1, 20, 14, 0, 0),
            depth=1,
            is_hidden=False,
            permissions="644",
            authorship=Authorship(author="Alice"),
        )
        assert rec.author == "Alice"

    def test_file_record_replace_preserves_authorship(self) -> None:
        """dataclasses.replace(classification=...) keeps existing authorship value."""
        import dataclasses
        rec = FileRecord(
            path=Path("/tmp/project/readme.md"),
            name="readme.md",
            extension=".md",
            size_bytes=1024,
            mtime=datetime(2025, 1, 15, 10, 30, 0),
            creation_time=datetime(2025, 1, 10, 8, 0, 0),
            atime=datetime(2025, 1, 20, 14, 0, 0),
            depth=1,
            is_hidden=False,
            permissions="644",
            authorship=Authorship(author="Alice"),
        )
        updated = dataclasses.replace(rec, classification=Classification(category="Documentos"))
        assert updated.author == "Alice"
        assert updated.category == "Documentos"

    def test_file_record_replace_sets_authorship(self) -> None:
        """dataclasses.replace(authorship=...) updates the authorship slot."""
        import dataclasses
        rec = FileRecord(
            path=Path("/tmp/project/readme.md"),
            name="readme.md",
            extension=".md",
            size_bytes=1024,
            mtime=datetime(2025, 1, 15, 10, 30, 0),
            creation_time=datetime(2025, 1, 10, 8, 0, 0),
            atime=datetime(2025, 1, 20, 14, 0, 0),
            depth=1,
            is_hidden=False,
            permissions="644",
        )
        updated = dataclasses.replace(rec, authorship=Authorship(author="Bob"))
        assert updated.author == "Bob"

    def test_file_record_author_property_raises_attribute_error(self, sample_file_record: FileRecord) -> None:
        """Assignment to author (property) raises AttributeError, not FrozenInstanceError."""
        with pytest.raises(AttributeError):
            sample_file_record.author = "Eve"  # type: ignore[misc]


# ---------------------------------------------------------------------------
# DirectoryRecord
# ---------------------------------------------------------------------------

class TestDirectoryRecord:
    """REQ-MOD-02: DirectoryRecord dataclass."""

    def test_creation(self, sample_directory_record: DirectoryRecord) -> None:
        """MOD-02a: All three fields accessible and frozen."""
        rec = sample_directory_record
        assert rec.path == Path("/tmp/project/empty_dir")
        assert rec.depth == 1
        assert rec.is_hidden is False

    def test_immutability(self, sample_directory_record: DirectoryRecord) -> None:
        """Frozen instance raises FrozenInstanceError on assignment."""
        with pytest.raises(dataclasses.FrozenInstanceError):
            sample_directory_record.depth = 99  # type: ignore[misc]


# ---------------------------------------------------------------------------
# ScanResult
# ---------------------------------------------------------------------------

class TestScanResult:
    """REQ-MOD-03: ScanResult container."""

    def test_populated_data(self, sample_scan_result: ScanResult) -> None:
        """MOD-03a: ScanResult holds provided records."""
        assert len(sample_scan_result.files) == 1
        assert len(sample_scan_result.directories) == 1
        assert sample_scan_result.root_path == Path("/tmp/project")

    def test_empty_lists(self) -> None:
        """MOD-03b: ScanResult with empty lists (not None)."""
        result = ScanResult(
            files=[],
            directories=[],
            root_path=Path("/tmp"),
        )
        assert result.files == []
        assert result.directories == []
        assert result.errors == []

    def test_errors_default_factory(self) -> None:
        """Errors field defaults to empty list via default_factory."""
        result = ScanResult(
            files=[],
            directories=[],
            root_path=Path("/tmp"),
        )
        assert isinstance(result.errors, list)
        assert len(result.errors) == 0


# ---------------------------------------------------------------------------
# AnalysisResult
# ---------------------------------------------------------------------------

class TestAnalysisResult:
    """REQ-MOD-04: AnalysisResult dataclass."""

    def test_default_construction(self) -> None:
        """MOD-04a: All fields have sensible defaults."""
        result = AnalysisResult()
        assert result.total_files == 0
        assert result.total_size_bytes == 0
        assert result.by_category == {}
        assert result.top_largest == []
        assert result.inactive_files == []
        assert result.zero_byte_files == []
        assert result.empty_directories == []
        assert result.duplicates_by_name == {}
        assert result.timeline == {}
        assert result.permission_issues == []

    def test_is_mutable(self) -> None:
        """MOD-04b: AnalysisResult is NOT frozen — fields can be assigned."""
        result = AnalysisResult()
        result.total_files = 42
        result.total_size_bytes = 999
        result.by_category = {"Codigo": {"count": 10}}
        assert result.total_files == 42
        assert result.total_size_bytes == 999
        assert result.by_category == {"Codigo": {"count": 10}}

    def test_default_collections_are_independent(self) -> None:
        """Default empty collections must be independent across instances."""
        a = AnalysisResult()
        b = AnalysisResult()
        a.top_largest.append("file1")
        assert b.top_largest == []
        a.by_category["x"] = 1
        assert b.by_category == {}

    def test_importable(self) -> None:
        """MOD-04c: AnalysisResult is importable from fsaudit.analyzer.metrics."""
        from fsaudit.analyzer.metrics import AnalysisResult as AR
        assert AR is AnalysisResult
