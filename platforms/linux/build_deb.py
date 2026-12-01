"""Build the experimental Ubuntu .deb without root or third-party build tools."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PACKAGING = ROOT / "platforms" / "linux" / "packaging"
EXTENSION_FILES = (
    "main.py", "Addons.xcu", "META-INF/manifest.xml",
    "description.xml", "description.txt",
)


def copy_file(source, destination, mode=0o644):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    destination.chmod(mode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    if not shutil.which("dpkg-deb"):
        parser.error("dpkg-deb is required (build on Ubuntu/Debian)")
    control = (PACKAGING / "control").read_text(encoding="utf-8")
    fields = dict(line.split(": ", 1) for line in control.splitlines()
                  if line and not line.startswith(" ") and ": " in line)
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    name = f'{fields["Package"]}_{fields["Version"]}_{fields["Architecture"]}.deb'

    # Syntax and pure-Python regression tests before creating the installer.
    subprocess.run([sys.executable, "-m", "unittest", "discover",
                    "-s", str(ROOT / "platforms" / "linux"),
                    "-p", "test_*.py"], check=True)
    with tempfile.TemporaryDirectory(prefix="openpoll-deb-") as directory:
        stage = Path(directory) / "package"
        stage.mkdir(mode=0o755)
        payload = stage / "usr/share/libreoffice-openpoll"
        for relative in (
            "platforms/linux/openpoll_linux.py",
            "platforms/linux/x11_visibility.py",
            "platforms/windows/uno_monitor.py",
        ):
            source = ROOT / relative
            compile(source.read_bytes(), str(source), "exec")
            copy_file(source, payload / relative)

        # Bundled extension directory: owned entirely by dpkg, no root
        # unopkg invocation or per-user profile changes in maintainer scripts.
        extension = (stage / "usr/lib/libreoffice/share/extensions"
                     / "libreoffice-openpoll")
        for relative in EXTENSION_FILES:
            copy_file(ROOT / "extension" / relative, extension / relative)

        copy_file(PACKAGING / "libreoffice-openpoll",
                  stage / "usr/bin/libreoffice-openpoll", 0o755)
        copy_file(PACKAGING / "libreoffice-openpoll.desktop",
                  stage / "usr/share/applications/libreoffice-openpoll.desktop")
        doc = stage / "usr/share/doc/libreoffice-openpoll"
        copy_file(ROOT / "LICENSE", doc / "copyright")
        copy_file(ROOT / "platforms/linux/README.md", doc / "README.md")
        copy_file(PACKAGING / "control", stage / "DEBIAN/control")

        # Normalize directory permissions regardless of the builder's umask.
        for path in stage.rglob("*"):
            if path.is_dir():
                path.chmod(0o755)
        # Atomic replacement of a previous build only after successful creation.
        with tempfile.TemporaryDirectory(prefix=".openpoll-", dir=output) as temp:
            artifact = Path(temp) / name
            subprocess.run(["dpkg-deb", "--root-owner-group", "--build",
                            str(stage), str(artifact)], check=True)
            subprocess.run(["dpkg-deb", "--info", str(artifact)], check=True)
            os.replace(artifact, output / name)
    print(f"Installer: {output / name}")


if __name__ == "__main__":
    main()
