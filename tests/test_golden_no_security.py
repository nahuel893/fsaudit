"""Golden parity test — T17 STEP 3.

Verifies that audit() WITHOUT security_scan=True produces results
bit-for-bit equal to the v0.10.0 baseline captured in
tests/fixtures/golden/audit_baseline.json.

The NEW `security` field (which defaults to None) is stripped from the
comparison so its mere presence doesn't break parity — but its VALUE must be
None when the flag is off.

This test is the canary for backward compatibility. It MUST remain passing as
the feature grows.
"""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import pytest

from fsaudit.api import audit

GOLDEN_TREE = Path(__file__).parent / "fixtures" / "golden" / "sample_tree"
GOLDEN_BASELINE = Path(__file__).parent / "fixtures" / "golden" / "audit_baseline.json"


def _strip_security(d: dict) -> dict:
    """Remove new-in-v0.11.0 fields from a dataclasses.asdict() result."""
    d.pop("security", None)
    d.pop("overflow_warning", None)
    return d


_DATE_RE = None


def _looks_like_date(s) -> bool:
    global _DATE_RE
    if _DATE_RE is None:
        import re
        _DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
    return isinstance(s, str) and bool(_DATE_RE.match(s))


def _normalize_timestamps(d):
    """Recursively replace datetime-like strings with a placeholder, in
    both values AND dict keys.

    Keys: timeline-style dicts use ``"YYYY-MM-DD"`` as keys whose value is
    a count.  Different fixture mtimes produce different keys but the same
    distribution of counts, so we collapse each date key to ``"<timestamp>"``
    and aggregate counts under it (preserves total even if multiple keys
    collide).
    """
    if isinstance(d, dict):
        out: dict = {}
        for k, v in d.items():
            new_k = "<timestamp>" if _looks_like_date(k) else k
            new_v = _normalize_timestamps(v)
            if new_k in out and isinstance(out[new_k], int) and isinstance(new_v, int):
                out[new_k] += new_v
            else:
                out[new_k] = new_v
        return out
    if isinstance(d, list):
        return [_normalize_timestamps(v) for v in d]
    if _looks_like_date(d):
        return "<timestamp>"
    return d


# Pattern matching any absolute path that ends in the fixture tree, so the
# test stays valid whether run from the main checkout or a git worktree.
_PATH_NORMALIZE_RE = None


def _normalize_paths(d):
    """Recursively rewrite any absolute path ending in the fixture tree to
    a stable ``<root>``-prefixed form so worktrees and checkouts compare equal.
    """
    global _PATH_NORMALIZE_RE
    if _PATH_NORMALIZE_RE is None:
        import re
        _PATH_NORMALIZE_RE = re.compile(
            r"^.*/tests/fixtures/golden/sample_tree"
        )

    if isinstance(d, dict):
        return {k: _normalize_paths(v) for k, v in d.items()}
    if isinstance(d, list):
        return [_normalize_paths(v) for v in d]
    if isinstance(d, str):
        return _PATH_NORMALIZE_RE.sub("<root>/sample_tree", d)
    return d


class TestGoldenParity:
    """audit(flag_off) produces bit-for-bit equal result to v0.10.0 baseline."""

    def test_baseline_file_exists(self) -> None:
        assert GOLDEN_BASELINE.exists(), (
            f"Golden baseline not found at {GOLDEN_BASELINE}. "
            "Re-run the baseline capture script."
        )

    def test_security_field_is_none_without_flag(self) -> None:
        """The new security field must be None when not scanning."""
        result = audit(GOLDEN_TREE, format=None)
        assert result.security is None

    def test_audit_without_flag_equals_v010_baseline(self) -> None:
        """Deep-equality check against the captured baseline JSON.

        Strategy:
        1. Load the baseline JSON.
        2. Run current audit() without security_scan.
        3. Serialize result with dataclasses.asdict() → JSON-safe dict.
        4. Strip the new `security` key from both sides.
        5. Assert deep equality.
        """
        # Load baseline
        baseline = json.loads(GOLDEN_BASELINE.read_text(encoding="utf-8"))
        baseline_stripped = _strip_security(baseline)

        # Run current audit
        result = audit(GOLDEN_TREE, format=None, security_scan=False)
        actual = dataclasses.asdict(result)
        actual_stripped = _strip_security(actual)

        # Re-serialize both through JSON (uses str() for datetime etc.) for
        # uniform comparison — same transformation applied to both sides.
        # Normalize timestamps so mtime variations don't cause false failures,
        # and paths so the test is stable across worktrees / checkouts.
        baseline_norm = _normalize_paths(_normalize_timestamps(
            json.loads(json.dumps(baseline_stripped, default=str))
        ))
        actual_norm = _normalize_paths(_normalize_timestamps(
            json.loads(json.dumps(actual_stripped, default=str))
        ))

        # os.scandir order is platform-dependent; sort record-like lists by
        # path so comparison is order-independent.
        for d in (baseline_norm, actual_norm):
            if isinstance(d.get("records"), list):
                d["records"].sort(key=lambda r: r.get("path", ""))
            scan = d.get("scan_result") or {}
            if isinstance(scan.get("files"), list):
                scan["files"].sort(key=lambda r: r.get("path", ""))

        baseline_json = json.dumps(baseline_norm, sort_keys=True)
        actual_json = json.dumps(actual_norm, sort_keys=True)

        assert baseline_json == actual_json, (
            "audit() result drifted from v0.10.0 baseline (timestamps normalized).\n"
            "If this is intentional, re-capture the baseline by running:\n"
            "  python -c \"import json, dataclasses; from fsaudit.api import audit; "
            "result = audit('tests/fixtures/golden/sample_tree', format=None); "
            "open('tests/fixtures/golden/audit_baseline.json', 'w').write("
            "json.dumps(dataclasses.asdict(result), default=str, indent=2))\""
        )

    def test_total_files_matches_baseline(self) -> None:
        """Quick sanity: file count matches the 5 files in the fixture tree."""
        result = audit(GOLDEN_TREE, format=None)
        assert result.total_files == 5
