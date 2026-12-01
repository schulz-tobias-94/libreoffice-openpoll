"""Package the shared LibreOffice extension using only Python's standard library."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse

ROOT = Path(__file__).resolve().parents[1]
FILES = ("main.py", "Addons.xcu", "META-INF/manifest.xml", "description.xml", "description.txt")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "platforms/windows/DirectPoll-Impress-Menu.oxt")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output, "w", compression=ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / "extension" / name, name)
    print(args.output.resolve())

if __name__ == "__main__":
    main()
