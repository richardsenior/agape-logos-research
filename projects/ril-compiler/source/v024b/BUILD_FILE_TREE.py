from pathlib import Path

ROOT = Path(__file__).resolve().parent
lines = []
for path in sorted(ROOT.rglob("*")):
    relative = path.relative_to(ROOT)
    if any(part in {"__pycache__", ".pytest_cache", "manifests"} for part in relative.parts) or str(relative) == "FILE_TREE.txt":
        continue
    suffix = "/" if path.is_dir() else ""
    lines.append(str(relative) + suffix)
(ROOT / "FILE_TREE.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"tree_entries={len(lines)}")
