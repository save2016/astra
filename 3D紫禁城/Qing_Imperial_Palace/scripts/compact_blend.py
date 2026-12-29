"""Lossless Zstandard re-framing of Blender 4.3 saves. No Blender data is edited."""

import shutil
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def compact(path):
    """Preserve random access. Keep Blender's native file when zstd is unavailable."""
    zstd = shutil.which("zstd")
    if not zstd or path.stat().st_size < 128 * 1024:
        return

    # Zstandard seekable format: independent frames plus a skippable seek table.
    # A complete decompression comparison is mandatory before replacing a save.
    def unpack(src):
        return subprocess.check_output([zstd, "-qdc", str(src)])

    raw = unpack(path)
    if not raw.startswith(b"BLENDER"):
        raise ValueError(path)
    with TemporaryDirectory(dir=path.parent) as td:
        temp = Path(td) / path.name
        entries = []
        with temp.open("wb") as stream:
            size = 4 * 1024**2
            for offset in range(0, len(raw), size):
                block = raw[offset : offset + size]
                frame = subprocess.check_output(
                    [zstd, "-q", "-13", "-c", f"--stream-size={len(block)}"], input=block
                )
                entries.append(struct.pack("<II", len(frame), len(block)))
                stream.write(frame)
            table = b"".join(entries) + struct.pack("<IBI", len(entries), 0, 0x8F92EAB1)
            stream.write(struct.pack("<II", 0x184D2A5E, len(table)))
            stream.write(table)
        if temp.stat().st_size < path.stat().st_size:
            if unpack(temp) != raw:
                raise RuntimeError(f"无损比对失败 {path}")
            temp.replace(path)
