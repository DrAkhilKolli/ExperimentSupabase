from pathlib import Path

import pytest

from fhir_mcp.graphql_loader import (
    available_releases,
    ensure_release_available,
    list_resources,
    load_release_sdl,
    load_resource_sdl,
)


def test_available_releases_empty(tmp_path: Path) -> None:
    assert available_releases(schema_root=tmp_path) == []


def test_resource_listing_and_loading(tmp_path: Path) -> None:
    release_dir = tmp_path / "R4B"
    release_dir.mkdir(parents=True)
    patient_path = release_dir / "Patient.graphql"
    patient_path.write_text("type Patient { id: ID }", encoding="utf-8")

    assert available_releases(schema_root=tmp_path) == ["R4B"]
    assert list_resources("R4B", schema_root=tmp_path) == ["Patient"]
    assert load_resource_sdl("R4B", "Patient", schema_root=tmp_path) == "type Patient { id: ID }"
    assert load_release_sdl("R4B", schema_root=tmp_path) == {"Patient": "type Patient { id: ID }"}


def test_ensure_release_available_without_auto_download(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        ensure_release_available("R4B", schema_root=tmp_path, auto_download=False)

    release_dir = tmp_path / "R4B"
    release_dir.mkdir()
    assert ensure_release_available("R4B", schema_root=tmp_path) == release_dir
