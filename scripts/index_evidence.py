"""Indexa evidencias por hash y detecta archivos duplicados sin modificar originales."""

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def inventory(directory):
    root = Path(directory).resolve()
    allowed = {".md", ".txt", ".csv", ".json", ".png", ".jpg", ".jpeg", ".jfif", ".mp4", ".webm"}
    files, grouped = [], defaultdict(list)
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in allowed:
            continue
        digest = hashlib.sha256()
        with path.open("rb") as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(block)
        relative = path.relative_to(root).as_posix()
        fingerprint = digest.hexdigest()
        files.append({"path": relative, "bytes": path.stat().st_size, "sha256": fingerprint})
        grouped[fingerprint].append(relative)
    return {
        "files": files,
        "duplicateGroups": [paths for paths in grouped.values() if len(paths) > 1],
        "note": "Un hash demuestra identidad de archivo, no la veracidad ni independencia del ensayo.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error("La carpeta de evidencia no existe")
    print(json.dumps(inventory(args.directory), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
