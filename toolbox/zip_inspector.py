from __future__ import annotations

import io
import zipfile
from pathlib import PurePosixPath

SUSPICIOUS_SUFFIXES = {".exe", ".dll", ".so", ".dylib", ".bat", ".cmd", ".ps1", ".sh"}
ENTRY_HINTS = {"main.py", "app.py", "bot.py", "package.json", "pyproject.toml", "requirements.txt", "Dockerfile", "README.md"}


class ZipInspectionError(ValueError):
    pass


def inspect_zip(data: bytes, *, max_zip_mb: int = 40, max_files: int = 500, max_unpacked_mb: int = 200) -> dict:
    if len(data) > max_zip_mb * 1024 * 1024:
        raise ZipInspectionError(f"ZIP is larger than the {max_zip_mb} MB upload limit.")
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, OSError) as exc:
        raise ZipInspectionError("The uploaded file is not a valid ZIP archive.") from exc

    with archive:
        infos = archive.infolist()
        if len(infos) > max_files:
            raise ZipInspectionError(f"ZIP contains too many entries (limit: {max_files}).")
        total_size = sum(info.file_size for info in infos)
        if total_size > max_unpacked_mb * 1024 * 1024:
            raise ZipInspectionError(f"Unpacked content exceeds the {max_unpacked_mb} MB safety limit.")
        paths: list[str] = []
        flags: list[str] = []
        for info in infos:
            path = PurePosixPath(info.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in info.filename:
                raise ZipInspectionError("ZIP contains an unsafe path (path traversal). Archive rejected.")
            unix_mode = (info.external_attr >> 16) & 0o170000
            if unix_mode == 0o120000:
                flags.append(f"Symlink entry: {info.filename}")
            if path.suffix.lower() in SUSPICIOUS_SUFFIXES:
                flags.append(f"Executable or native binary present: {info.filename}")
            if not info.is_dir():
                paths.append(info.filename)
        lower_names = {PurePosixPath(p).name.lower() for p in paths}
        hints = sorted(name for name in ENTRY_HINTS if name.lower() in lower_names)
        return {
            "file_count": len(paths),
            "unpacked_bytes": total_size,
            "top_level": sorted({PurePosixPath(p).parts[0] for p in paths if PurePosixPath(p).parts})[:30],
            "entry_hints": hints,
            "warnings": flags[:30],
            "safe_to_extract": not flags,
            "execution_allowed": False,
            "note": "Inspection only. Third-party code is never executed by the Telegram bot.",
        }
