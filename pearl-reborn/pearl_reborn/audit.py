"""Bounded, read-only inventory and printable-string scan of a supplied ZIP."""
import re, zipfile, sys
from pathlib import Path

PATTERNS = [rb'KeyAuth', rb'license', rb'activation', rb'update', rb'ocr', rb'capture', rb'pyautogui', rb'PySide', rb'Nuitka', rb'Roblox']
MAX_ENTRIES = 20000
MAX_MEMBER = 120_000_000
MAX_TOTAL = 1_000_000_000

def audit(path, out):
    archive = Path(path)
    lines = [f"Package inventory: {archive.name}", "Scope: filenames, sizes, and selected printable strings only. Read-only; no binary modification, decryption, or authentication bypass.", ""]
    with zipfile.ZipFile(archive) as zf:
        infos = zf.infolist()
        expanded = sum(item.file_size for item in infos)
        if len(infos) > MAX_ENTRIES:
            raise ValueError(f"Archive has too many entries ({len(infos)}); limit is {MAX_ENTRIES}")
        if expanded > MAX_TOTAL:
            raise ValueError(f"Expanded archive exceeds safety limit ({expanded} bytes)")
        lines.append(f"Entries: {len(infos)}; compressed bytes: {archive.stat().st_size}; expanded bytes: {expanded}")
        lines.append("\nFILES:")
        for item in infos:
            lines.append(f"{item.file_size:>12}  {item.filename}")
        lines.append("\nMATCHED STRINGS:")
        for item in infos:
            if item.is_dir() or item.file_size > MAX_MEMBER:
                continue
            try:
                data = zf.read(item)
            except Exception:
                continue
            hits = set()
            for pattern in PATTERNS:
                for match in re.finditer(pattern, data, re.I):
                    snippet = data[max(0, match.start()-48):min(len(data), match.end()+80)]
                    snippet = re.sub(rb'[^\x20-\x7e]', b' ', snippet).decode('ascii', 'ignore').strip()
                    if snippet:
                        hits.add(snippet[:180])
            if hits:
                lines.append(f"\n[{item.filename}]")
                lines.extend("  " + hit for hit in sorted(hits)[:80])
    Path(out).write_text("\n".join(lines), encoding="utf-8")
    return len(infos)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Usage: python -m pearl_reborn.audit original.zip audit.txt")
    print(f"Audited {audit(sys.argv[1], sys.argv[2])} entries")
