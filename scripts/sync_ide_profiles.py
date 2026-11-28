#!/usr/bin/env python
"""Generate Murasaki agent profiles and workflow skills for all supported IDEs."""
from __future__ import annotations

import argparse
from pathlib import Path

from sync_native_agents import generate_profiles as generate_native_profiles
from sync_native_agents import validate_routing_destinations
from sync_vscode_agents import generate_profiles as generate_vscode_profiles
import build_qoder_plugin

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target-root",
        type=Path,
        default=ROOT,
        help="Project root receiving the generated profiles (defaults to the Murasaki checkout).",
    )
    args = parser.parse_args()
    target_root = args.target_root.resolve()
    validate_routing_destinations(target_root)
    vscode_count = generate_vscode_profiles(target_root)
    native_count = generate_native_profiles(target_root)
    qoder_status = build_qoder_plugin.main()
    if qoder_status != 0:
        raise RuntimeError("Qoder plugin generation failed")
    print(f"Generated {vscode_count + native_count} native agent profiles and refreshed the Qoder plugin.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
