"""Utilities for working with local FHIR GraphQL schema definitions."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Optional

SCHEMA_ROOT = Path(__file__).resolve().parents[2] / "scripts" / "fhir.schema.graphql"


def _resolve_schema_root(schema_root: Optional[Path] = None) -> Path:
    root = Path(schema_root) if schema_root else SCHEMA_ROOT
    return root


def available_releases(schema_root: Optional[Path] = None) -> List[str]:
    """Return the list of FHIR releases that have downloaded GraphQL SDL files."""
    root = _resolve_schema_root(schema_root)
    if not root.exists():
        return []
    return sorted([item.name for item in root.iterdir() if item.is_dir()])


def list_resources(release: str, schema_root: Optional[Path] = None) -> List[str]:
    """List all resource SDL files available for a given release."""
    release_dir = _resolve_schema_root(schema_root) / release
    if not release_dir.exists():
        raise FileNotFoundError(f"No GraphQL schema found for release '{release}'.")
    return sorted(path.stem for path in release_dir.glob("*.graphql"))


def load_resource_sdl(
    release: str,
    resource: str,
    schema_root: Optional[Path] = None,
) -> str:
    """Load the SDL for a specific FHIR resource in a release."""
    release_dir = _resolve_schema_root(schema_root) / release
    if not release_dir.exists():
        raise FileNotFoundError(f"No GraphQL schema found for release '{release}'.")

    candidate_paths = list(release_dir.glob(f"{resource}.graphql"))
    if not candidate_paths:
        raise FileNotFoundError(
            f"Resource '{resource}' GraphQL SDL not found for release '{release}'."
        )
    return candidate_paths[0].read_text(encoding="utf-8")


def load_release_sdl(
    release: str,
    schema_root: Optional[Path] = None,
) -> Dict[str, str]:
    """Load the SDL for every resource in the specified release."""
    release_dir = _resolve_schema_root(schema_root) / release
    if not release_dir.exists():
        raise FileNotFoundError(f"No GraphQL schema found for release '{release}'.")

    content: Dict[str, str] = {}
    for path in sorted(release_dir.glob("*.graphql")):
        content[path.stem] = path.read_text(encoding="utf-8")
    return content


def ensure_release_available(
    release: str,
    schema_root: Optional[Path] = None,
    auto_download: bool = False,
    downloader: Optional[str] = None,
    extra_args: Optional[Iterable[str]] = None,
) -> Path:
    """Ensure the schema for ``release`` exists locally.

    When ``auto_download`` is ``True`` the helper will invoke the
    ``scripts/download_fhir_schemas.py`` script to fetch the bundle. This keeps
    runtime modules declarative while avoiding an unconditional download.
    """

    release_dir = _resolve_schema_root(schema_root) / release
    if release_dir.exists():
        return release_dir

    if not auto_download:
        raise FileNotFoundError(f"GraphQL schema for release '{release}' not found")

    script_path = Path(__file__).resolve().parents[2] / "scripts" / "download_fhir_schemas.py"
    executable = Path(downloader) if downloader else script_path
    if not executable.exists():
        raise FileNotFoundError(
            "Unable to auto-download schemas; helper script is missing."
        )

    import subprocess

    cmd = [str(executable), "--releases", release, "--overwrite"]
    if extra_args:
        cmd.extend(list(extra_args))
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as exc:  # pragma: no cover - subprocess guard
        raise RuntimeError(f"Schema download failed for release '{release}': {exc}")

    if not release_dir.exists():
        raise RuntimeError(
            f"Schema download reported success but '{release_dir}' is still missing"
        )
    return release_dir
