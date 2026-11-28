#!/usr/bin/env python
"""Build a downloadable ZIP of generated Murasaki workspace agent profiles."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_DIRECTORY = "Murasaki-IDE-Workspace"


def project_version(project_root: Path = ROOT) -> str:
    with (project_root / "pyproject.toml").open("rb") as project_file:
        return tomllib.load(project_file)["project"]["version"]


def install_instructions(version: str) -> str:
    return f"""# Murasaki IDE workspace bundle

Version: {version}

This archive installs Murasaki's native workspace agent profiles for Claude Code,
Qoder, VS Code, Codex, OpenCode, and Antigravity. It is a workspace-profile bundle,
not a universal IDE extension or a separately published Python provider.

## Install

1. Extract this archive to a folder.
2. Open a terminal in the project workspace where you want to use Murasaki.
3. Run the included installer, pointing it at the extracted bundle:

   ```powershell
   python C:\\path\\to\\Murasaki-IDE-Workspace\\install.py
   ```

   To install into a different project, add `--target-root C:\\path\\to\\project`.
   Python 3.11 or newer is required to run the installer.
4. Open or refresh that project in your IDE and select `murasaki-boss` when the
   host requires explicit agent selection. Use the model and provider configured
   in that IDE; the native profiles do not require a separate provider adapter.

The installer adds the host-specific profile folders, shared `AGENTS.md`
instructions, workflow skills, and the OpenCode default-agent configuration.
It overwrites only files carrying Murasaki's generated-file marker. User-owned
files are left unchanged. If a file conflicts, the installer reports it and exits
with status 1; merge the Murasaki content manually and run the installer again.
Existing OpenCode configuration files are never replaced; merge
`default_agent: "murasaki-boss"` into the existing configuration if needed.

Profile discovery, automatic routing, and subagent support depend on the IDE and
its version. Consult the Murasaki user manual for host-specific behavior. The
separate Qoder CLI plugin wrapper and Python MCP runtime are not required for
native workspace profiles.
"""


def write_reproducible_zip(bundle_root: Path, archive_path: Path) -> None:
    with ZipFile(archive_path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for source in sorted(bundle_root.rglob("*")):
            if not source.is_file():
                continue
            relative = source.relative_to(bundle_root.parent).as_posix()
            info = ZipInfo(relative, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes())


def build_bundle(
    output_dir: Path,
    *,
    project_root: Path = ROOT,
    release_tag: str | None = None,
) -> Path:
    version = project_version(project_root)
    if release_tag is not None and release_tag != f"v{version}":
        raise ValueError(
            f"Release tag {release_tag!r} does not match project version v{version}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / f"murasaki-ide-workspace-{version}.zip"

    with tempfile.TemporaryDirectory(prefix="murasaki-ide-bundle-") as temporary:
        temporary_root = Path(temporary)
        generated_profiles = temporary_root / "profiles"
        subprocess.run(
            [
                sys.executable,
                str(project_root / "scripts" / "sync_ide_profiles.py"),
                "--target-root",
                str(generated_profiles),
            ],
            cwd=project_root,
            check=True,
        )

        bundle_root = temporary_root / BUNDLE_DIRECTORY
        shutil.copytree(generated_profiles, bundle_root / "profiles")
        shutil.copyfile(
            project_root / "scripts" / "install_ide_bundle.py",
            bundle_root / "install.py",
        )
        shutil.copyfile(project_root / "LICENSE", bundle_root / "LICENSE")
        (bundle_root / "INSTALL.md").write_text(
            install_instructions(version),
            encoding="utf-8",
            newline="\n",
        )
        write_reproducible_zip(bundle_root, archive_path)

    print(f"Created Murasaki workspace bundle: {archive_path}")
    return archive_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "dist",
        help="Directory receiving the release ZIP (defaults to dist/).",
    )
    parser.add_argument(
        "--release-tag",
        help="Optional Git tag; when provided it must exactly match v<project version>.",
    )
    args = parser.parse_args()
    try:
        build_bundle(
            args.output_dir.resolve(),
            project_root=ROOT,
            release_tag=args.release_tag,
        )
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
