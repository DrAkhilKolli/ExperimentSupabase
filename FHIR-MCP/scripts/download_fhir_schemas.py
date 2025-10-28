#!/usr/bin/env python3
"""Download official HL7 FHIR GraphQL schema bundles.

This helper automates fetching the published ``fhir.schema.graphql.zip`` archives
for one or more FHIR releases and expands their ``.graphql`` files into the
``scripts/fhir.schema.graphql`` directory so local tools can work with the SDL
artifacts. By default the script pulls the R4B bundle.

Example usage
-------------
```
python scripts/download_fhir_schemas.py --releases R4B R5
```
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Iterable
from urllib import request

BASE_URL_TEMPLATE = "https://hl7.org/fhir/{release}/fhir.schema.graphql.zip"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "fhir.schema.graphql"
DEFAULT_RELEASES = ("R4B",)


def _download_zip(url: str, target_path: Path) -> None:
    """Download ``url`` into ``target_path`` using urllib without extra deps."""
    with request.urlopen(url) as response, target_path.open("wb") as fh:
        shutil.copyfileobj(response, fh)


def _extract_graphql_files(zip_path: Path, destination: Path) -> None:
    """Extract all ``.graphql`` files from ``zip_path`` into ``destination``."""
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.infolist():
            if member.is_dir():
                continue
            if not member.filename.lower().endswith(".graphql"):
                continue
            destination_path = destination / Path(member.filename).name
            with zf.open(member) as src, destination_path.open("wb") as dst:
                shutil.copyfileobj(src, dst)


def _prepare_directory(path: Path, overwrite: bool) -> None:
    """Ensure ``path`` exists and optionally clear it when overwriting."""
    if path.exists():
        if overwrite:
            shutil.rmtree(path)
        else:
            raise FileExistsError(
                f"Destination {path} already exists. Use --overwrite to replace it."
            )
    path.mkdir(parents=True, exist_ok=True)


def _process_release(
    release: str,
    output_dir: Path,
    overwrite: bool,
    base_url_template: str = BASE_URL_TEMPLATE,
) -> Path:
    """Download and extract a specific FHIR release bundle."""
    release = release.strip()
    if not release:
        raise ValueError("Release identifier cannot be empty")

    url = base_url_template.format(release=release)
    destination = output_dir / release
    _prepare_directory(destination, overwrite)

    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = Path(tmpdir) / "fhir.schema.graphql.zip"
        print(f"Downloading {release} schema from {url} ...")
        _download_zip(url, zip_path)
        print(f"Unpacking into {destination} ...")
        _extract_graphql_files(zip_path, destination)

    return destination


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--releases",
        nargs="+",
        default=list(DEFAULT_RELEASES),
        help="FHIR releases to download (e.g. R4, R4B, R5).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Target directory where .graphql files will be stored.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing release directories if they already exist.",
    )
    parser.add_argument(
        "--base-url-template",
        default=BASE_URL_TEMPLATE,
        help="Custom download URL template when mirroring (advanced).",
    )
    return parser.parse_args(list(argv))


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    args.output_dir.mkdir(parents=True, exist_ok=True)

    for release in args.releases:
        try:
            destination = _process_release(
                release=release,
                output_dir=args.output_dir,
                overwrite=args.overwrite,
                base_url_template=args.base_url_template,
            )
            graphql_files = sorted(destination.glob("*.graphql"))
            print(f"Stored {len(graphql_files)} SDL files under {destination}")
        except FileExistsError as exc:
            print(exc, file=sys.stderr)
            return 1
        except Exception as exc:  # pragma: no cover - defensive outer guard
            print(f"Failed to download {release}: {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
