#!/usr/bin/env python3
"""Download and validate external Boltz inference assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from dataclasses import asdict, dataclass
from pathlib import Path


BOLTZ_VERSION = "2.2.1"
BOLTZ1_REVISION = "7c1d83b779e4c65ecc37dfdf0c6b2788076f31e1"
BOLTZ2_REVISION = "6fdef46d763fee7fbb83ca5501ccceff43b85607"
MANIFEST_NAME = "TAFFISH_BOLTZ_ASSETS.json"


@dataclass(frozen=True)
class Asset:
    model: str
    relative_path: str
    url: str
    size: int
    sha256: str
    repository: str
    revision: str
    license: str = "MIT"
    archive: bool = False


BOLTZ2_ASSETS = (
    Asset(
        "boltz2",
        "mols.tar",
        f"https://huggingface.co/boltz-community/boltz-2/resolve/{BOLTZ2_REVISION}/mols.tar",
        1_855_662_080,
        "39e076d96dbec6b4e86982bbda16f3a53a2a60c9bdc17828d88f6f9a0c7d1fd7",
        "https://huggingface.co/boltz-community/boltz-2",
        BOLTZ2_REVISION,
        archive=True,
    ),
    Asset(
        "boltz2",
        "boltz2_conf.ckpt",
        f"https://huggingface.co/boltz-community/boltz-2/resolve/{BOLTZ2_REVISION}/boltz2_conf.ckpt",
        2_286_561_469,
        "090e82ac8c92f5e943fa1b39e7410a44027bea7243c0bbb3caa67a77fc1428e1",
        "https://huggingface.co/boltz-community/boltz-2",
        BOLTZ2_REVISION,
    ),
    Asset(
        "boltz2",
        "boltz2_aff.ckpt",
        f"https://huggingface.co/boltz-community/boltz-2/resolve/{BOLTZ2_REVISION}/boltz2_aff.ckpt",
        2_062_139_170,
        "dcc5cd3722b1c9eaa34267e4ae32f55cbbf1963f4c19319381ccfa30fdd2ca9e",
        "https://huggingface.co/boltz-community/boltz-2",
        BOLTZ2_REVISION,
    ),
)

BOLTZ1_ASSETS = (
    Asset(
        "boltz1",
        "ccd.pkl",
        f"https://huggingface.co/boltz-community/boltz-1/resolve/{BOLTZ1_REVISION}/ccd.pkl",
        345_859_128,
        "2d3b2f03a3c5665944adba51e33263511e51b21c9cd05d902f9c4b7c1e58d2f4",
        "https://huggingface.co/boltz-community/boltz-1",
        BOLTZ1_REVISION,
    ),
    Asset(
        "boltz1",
        "boltz1_conf.ckpt",
        f"https://huggingface.co/boltz-community/boltz-1/resolve/{BOLTZ1_REVISION}/boltz1_conf.ckpt",
        3_595_352_714,
        "fea245d912c570ec117b2277c2719f312a6fc109c07b6f6ef741690ee775c2f5",
        "https://huggingface.co/boltz-community/boltz-1",
        BOLTZ1_REVISION,
    ),
)

EXTRACTED_BOLTZ2_FILES = (
    "mols/ALA.pkl",
    "mols/GLY.pkl",
    "mols/DA.pkl",
    "mols/U.pkl",
)


def selected_assets(model: str) -> tuple[Asset, ...]:
    if model == "boltz2":
        return BOLTZ2_ASSETS
    if model == "boltz1":
        return BOLTZ1_ASSETS
    if model == "all":
        return BOLTZ2_ASSETS + BOLTZ1_ASSETS
    raise SystemExit(f"unsupported model selection: {model}")


def sha256sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_file(path: Path, asset: Asset, checksum: bool = True) -> list[str]:
    if not path.is_file():
        return [f"missing: {path}"]
    problems: list[str] = []
    if path.stat().st_size != asset.size:
        problems.append(
            f"size mismatch: {path} (got {path.stat().st_size}, expected {asset.size})"
        )
    if checksum and not problems and sha256sum(path) != asset.sha256:
        problems.append(f"SHA256 mismatch: {path}")
    return problems


def verify_extracted_boltz2(data_root: Path) -> list[str]:
    problems: list[str] = []
    mols = data_root / "mols"
    if not mols.is_dir():
        return [f"missing extracted CCD directory: {mols}"]
    for relative_path in EXTRACTED_BOLTZ2_FILES:
        path = data_root / relative_path
        if not path.is_file() or path.stat().st_size == 0:
            problems.append(f"missing or empty extracted CCD component: {path}")
    return problems


def print_asset(asset: Asset, data_root: Path) -> None:
    print(f"model:  {asset.model}")
    print(f"path:   {data_root / asset.relative_path}")
    print(f"url:    {asset.url}")
    print(f"bytes:  {asset.size}")
    print(f"sha256: {asset.sha256}")
    print(f"source: {asset.repository}@{asset.revision}")
    print(f"license: {asset.license}")


def download_asset(asset: Asset, data_root: Path, force: bool, dry_run: bool) -> None:
    destination = data_root / asset.relative_path
    if dry_run:
        print_asset(asset, data_root)
        return

    existing_problems = verify_file(destination, asset)
    if destination.exists() and not existing_problems:
        print(f"ok: {destination}")
        return
    if destination.exists() and not force:
        raise SystemExit("\n".join(existing_problems + ["rerun with --force to replace it"]))

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(f"{destination.name}.part")
    if force:
        destination.unlink(missing_ok=True)
        partial.unlink(missing_ok=True)
    print(f"download: {asset.url}")
    subprocess.run(
        [
            "curl",
            "-fL",
            "--retry",
            "8",
            "--retry-delay",
            "5",
            "--connect-timeout",
            "30",
            "-C",
            "-",
            "-o",
            str(partial),
            asset.url,
        ],
        check=True,
    )
    problems = verify_file(partial, asset)
    if problems:
        raise SystemExit("\n".join(problems))
    os.replace(partial, destination)
    print(f"ready: {destination}")


def safe_extract_mols(archive: Path, data_root: Path, force: bool) -> None:
    current_problems = verify_extracted_boltz2(data_root)
    if not current_problems:
        print(f"ok: {data_root / 'mols'}")
        return

    destination = data_root / "mols"
    if destination.exists() and not force:
        raise SystemExit("\n".join(current_problems + ["rerun with --force to replace it"]))
    if destination.exists():
        shutil.rmtree(destination)

    root = data_root.resolve()
    print(f"extract: {archive}")
    with tarfile.open(archive, "r") as handle:
        for member in handle:
            if not (member.isdir() or member.isfile()):
                raise SystemExit(f"unsafe non-file member in archive: {member.name}")
            destination_path = (data_root / member.name).resolve()
            if destination_path != root and root not in destination_path.parents:
                raise SystemExit(f"unsafe path in archive: {member.name}")
            handle.extract(member, data_root)  # noqa: S202 - validated above

    problems = verify_extracted_boltz2(data_root)
    if problems:
        raise SystemExit("Boltz-2 CCD extraction is incomplete:\n" + "\n".join(problems))
    print(f"ready: {data_root / 'mols'}")


def write_manifest(data_root: Path, model: str) -> None:
    assets = selected_assets(model)
    payload = {
        "schema": 1,
        "taffish_app": f"boltz-{BOLTZ_VERSION}",
        "selection": model,
        "assets": [asdict(asset) for asset in assets],
    }
    path = data_root / MANIFEST_NAME
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"manifest: {path}")


def download_command(args: argparse.Namespace) -> int:
    data_root = Path(args.data_root).expanduser().resolve()
    if not args.dry_run:
        data_root.mkdir(parents=True, exist_ok=True)
    for asset in selected_assets(args.model):
        download_asset(asset, data_root, args.force, args.dry_run)
    if args.model in {"boltz2", "all"} and not args.dry_run:
        safe_extract_mols(data_root / "mols.tar", data_root, args.force)
    if not args.dry_run:
        write_manifest(data_root, args.model)
    return 0


def load_checkpoint(path: Path) -> None:
    print(f"load checkpoint: {path}")
    code = (
        "import sys, torch; "
        "obj = torch.load(sys.argv[1], map_location='cpu', weights_only=False, mmap=True); "
        "assert isinstance(obj, dict) and obj"
    )
    subprocess.run([sys.executable, "-c", code, str(path)], check=True)


def check_command(args: argparse.Namespace) -> int:
    data_root = Path(args.data_root).expanduser().resolve()
    problems: list[str] = []
    for asset in selected_assets(args.model):
        problems.extend(verify_file(data_root / asset.relative_path, asset, not args.quick))
    if args.model in {"boltz2", "all"}:
        problems.extend(verify_extracted_boltz2(data_root))

    if problems:
        print("Boltz asset cache is incomplete or invalid:", file=sys.stderr)
        print("\n".join(problems), file=sys.stderr)
        return 1

    if args.load_checkpoint:
        for asset in selected_assets(args.model):
            if asset.relative_path.endswith(".ckpt"):
                load_checkpoint(data_root / asset.relative_path)

    mode = "size-only quick check" if args.quick else "size and SHA256 validation"
    print(f"Boltz asset cache is ready ({mode}): {data_root}")
    return 0


def build_parser(program: str) -> argparse.ArgumentParser:
    checking = program.endswith("check-assets")
    default_data_root = os.environ.get("BOLTZ_CACHE", ".") if checking else "."
    default_data_root_help = (
        "BOLTZ_CACHE or current working directory"
        if checking
        else "current working directory"
    )
    description = (
        "Validate a Boltz model and CCD cache"
        if checking
        else "Download pinned Boltz model and CCD assets"
    )
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--data-root",
        default=default_data_root,
        help=f"cache directory (default: {default_data_root_help})",
    )
    parser.add_argument(
        "--model",
        choices=("boltz2", "boltz1", "all"),
        default="boltz2",
        help="asset set to prepare or validate (default: boltz2)",
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="list supported asset sets and exit",
    )
    if checking:
        parser.add_argument(
            "--quick",
            action="store_true",
            help="check exact sizes but skip SHA256 hashing",
        )
        parser.add_argument(
            "--load-checkpoint",
            action="store_true",
            help="also deserialize checkpoints on CPU with PyTorch",
        )
    else:
        parser.add_argument(
            "--force",
            action="store_true",
            help="replace invalid existing files and extracted CCD data",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="print pinned assets without downloading",
        )
    return parser


def main() -> int:
    program = Path(sys.argv[0]).name
    parser = build_parser(program)
    args = parser.parse_args()
    if args.list_models:
        print("boltz2  default; structure, complexes, constraints, and affinity")
        print("boltz1  optional legacy Boltz-1 structure model")
        print("all     both complete asset sets")
        return 0
    if program.endswith("check-assets"):
        return check_command(args)
    return download_command(args)


if __name__ == "__main__":
    raise SystemExit(main())
