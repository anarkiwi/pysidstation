"""Preset lookup with synthetic bank data."""

from dataclasses import replace

import conftest
import pytest
from fixturecache import MissingFixture
from fixturecache.manifest import digest


def test_offline_sources(tmp_path, monkeypatch):
    """Ignore stale overrides, accept verified files and reuse cached objects."""
    source = tmp_path / "source"
    source.mkdir()
    bank = source / "bank.syx"
    bank.write_bytes(b"test")
    override = tmp_path / "override"
    override.write_bytes(b"bad")
    entry = replace(conftest.PRESETS, sha256=digest(bank))
    monkeypatch.setattr(conftest, "PRESETS", entry)
    monkeypatch.setenv("SIDSTATION_PRESETS", str(override))
    monkeypatch.setenv("FIXTURECACHE_DIR", str(tmp_path / "objects"))
    monkeypatch.setenv("FIXTURECACHE_OFFLINE", "1")
    monkeypatch.setenv("FIXTURECACHE_SOURCES", "")
    with pytest.raises(MissingFixture):
        conftest.resolve_presets()
    monkeypatch.setenv("FIXTURECACHE_SOURCES", str(source))
    assert conftest.resolve_presets().read_bytes() == b"test"
    bank.unlink()
    assert conftest.resolve_presets().read_bytes() == b"test"
    override.write_bytes(b"test")
    assert conftest.resolve_presets() == override
