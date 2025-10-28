"""Utilities for working with local FHIR GraphQL schema definitions."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Dict, Iterable, List, Optional


def _candidate_schema_roots() -> List[Path]:
    candidates: List[Path] = []
    env_override = os.getenv("FHIR_MCP_GRAPHQL_SCHEMA_ROOT")
    if env_override:
        candidates.append(Path(env_override))

    current = Path(__file__).resolve()
    for depth in (3, 2, 1):
        if len(current.parents) > depth:
            candidate = current.parents[depth] / "scripts" / "fhir.schema.graphql"
            candidates.append(candidate)

    package_data_candidate = current.parent / "data" / "fhir.schema.graphql"
    candidates.append(package_data_candidate)
    return candidates


def _default_schema_root() -> Path:
    for candidate in _candidate_schema_roots():
        if candidate.exists():
            return candidate
    candidates = _candidate_schema_roots()
    if candidates:
        return candidates[0]
    return Path.cwd() / "scripts" / "fhir.schema.graphql"


SCHEMA_ROOT = _default_schema_root()


def _resolve_schema_root(schema_root: Optional[Path] = None) -> Path:
    return Path(schema_root) if schema_root else SCHEMA_ROOT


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


def _discover_download_script() -> Path:
    current = Path(__file__).resolve()
    candidates: List[Path] = []
    for depth in (3, 2, 1):
        if len(current.parents) > depth:
            candidates.append(current.parents[depth] / "scripts" / "download_fhir_schemas.py")
    candidates.append(current.parent / "download_fhir_schemas.py")

    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Helper script download_fhir_schemas.py not found")


def ensure_release_available(
    release: str,
    schema_root: Optional[Path] = None,
    auto_download: bool = False,
    downloader: Optional[str] = None,
    extra_args: Optional[Iterable[str]] = None,
) -> Path:
    """Ensure the schema for ``release`` exists locally."""
    release_dir = _resolve_schema_root(schema_root) / release
    if release_dir.exists():
        return release_dir

    if not auto_download:
        raise FileNotFoundError(f"GraphQL schema for release '{release}' not found")

    script_path = Path(downloader) if downloader else _discover_download_script()
    if not script_path.exists():
        raise FileNotFoundError(
            "Unable to auto-download schemas; helper script is missing."
        )

    cmd = [str(script_path), "--releases", release, "--overwrite"]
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
