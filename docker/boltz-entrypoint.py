#!/usr/bin/env python3
"""Guard Boltz prediction against accidental multi-gigabyte downloads."""

from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path


UPSTREAM = "/usr/local/libexec/boltz-upstream"
TRUE_VALUES = {"1", "true", "yes", "on"}


def is_true(value: str) -> bool:
    return value.strip().lower() in TRUE_VALUES


def option_value(args: list[str], name: str, default: str | None = None) -> str | None:
    for index, argument in enumerate(args):
        if argument == name and index + 1 < len(args):
            return args[index + 1]
        if argument.startswith(f"{name}="):
            return argument.split("=", 1)[1]
    return default


def has_option(args: list[str], name: str) -> bool:
    return any(argument == name or argument.startswith(f"{name}=") for argument in args)


def normalize_platform_args(args: list[str]) -> list[str]:
    normalized = list(args)
    machine = platform.machine().lower()
    accelerator = option_value(normalized, "--accelerator")

    if machine in {"aarch64", "arm64"}:
        if accelerator in {"gpu", "tpu"}:
            print(
                "boltz: native linux/arm64 is a CPU runtime; use "
                "--accelerator cpu --no_kernels.",
                file=sys.stderr,
            )
            raise SystemExit(64)
        if accelerator is None:
            normalized.extend(["--accelerator", "cpu"])
            accelerator = "cpu"
            print(
                "boltz: native linux/arm64 selected CPU inference automatically.",
                file=sys.stderr,
            )

    if accelerator in {"cpu", "tpu"} and not has_option(normalized, "--no_kernels"):
        normalized.append("--no_kernels")
        print(
            f"boltz: added --no_kernels for {accelerator} inference.",
            file=sys.stderr,
        )
    return normalized


def check_prediction_assets(args: list[str]) -> None:
    model = option_value(args, "--model", "boltz2")
    cache = option_value(
        args,
        "--cache",
        os.environ.get("BOLTZ_CACHE", "/opt/boltz-cache"),
    )
    assert model is not None and cache is not None
    command = [
        "/usr/local/bin/boltz-check-assets",
        "--data-root",
        str(Path(cache).expanduser()),
        "--model",
        model,
        "--quick",
    ]
    result = subprocess.run(command, check=False)
    if result.returncode == 0:
        return

    if is_true(os.environ.get("TAFFISH_BOLTZ_ALLOW_DOWNLOAD", "0")):
        print(
            "boltz: warning: required assets are incomplete; upstream "
            "automatic downloads are explicitly enabled.",
            file=sys.stderr,
        )
        return

    print(
        "boltz: refusing an implicit network download during prediction.\n"
        "Prepare and mount a complete cache with boltz-download-assets, "
        "or explicitly set TAFFISH_BOLTZ_ALLOW_DOWNLOAD=1.",
        file=sys.stderr,
    )
    raise SystemExit(66)


def main() -> None:
    args = sys.argv[1:]
    command = args[0] if args and not args[0].startswith("-") else ""

    if command == "predict" and not any(arg in {"-h", "--help"} for arg in args[1:]):
        prediction_args = normalize_platform_args(args[1:])
        check_prediction_assets(prediction_args)
        if has_option(prediction_args, "--use_msa_server"):
            print(
                "boltz: note: --use_msa_server calls the configured remote "
                "MMseqs2 service and is not an offline prediction path.",
                file=sys.stderr,
            )
        args = ["predict", *prediction_args]

    os.execv(UPSTREAM, [UPSTREAM, *args])


if __name__ == "__main__":
    main()
