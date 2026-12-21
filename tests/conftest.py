"""Verified Elektron presets from local files or the official sound pack."""

import os
from pathlib import Path

import pytest
from fixturecache import Cache, Entry, MissingFixture
from fixturecache.manifest import digest

PRESETS = Entry(
    sha256="c5602e2b866a6e66514e2bbc3fe1fe8f0b7629c6daa0774d217ab5c7f084a41f",
    archive="https://www.elektron.se/media/2024/09/SidStation_patches.zip",
    archive_sha256="30e743b97a1ee4f960b2dda2dee480ed2af5cf60f0dc73adb908f068e9a31bfa",
    member="SidStation_Presets_r1.syx",
)
CACHE_PATH = Path(__file__).parent / "data" / PRESETS.member


def resolve_presets() -> Path:
    """Prefer verified local overrides and previously cached banks."""
    override = os.getenv("SIDSTATION_PRESETS")
    for path in [Path(override), CACHE_PATH] if override else [CACHE_PATH]:
        try:
            if digest(path) == PRESETS.sha256:
                return path
        except OSError:
            continue
    return Cache().resolve(PRESETS)


@pytest.fixture(scope="session", name="presets_bytes")
def fixture_presets_bytes() -> bytes:
    """Factory bank bytes, skipping only when the fixture is unavailable."""
    try:
        return resolve_presets().read_bytes()
    except MissingFixture as exc:
        return pytest.skip(f"{exc}; set SIDSTATION_PRESETS to a local {PRESETS.member}")


@pytest.fixture(scope="session")
def presets_path(tmp_path_factory, presets_bytes) -> Path:
    """Give file-based tests a named copy outside the object store."""
    path = tmp_path_factory.mktemp("presets") / PRESETS.member
    path.write_bytes(presets_bytes)
    return path
