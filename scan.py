"""
 Downloads Doctor - Day 1: build an inventory of every file in a folder.

READ-ONLY: this script only looks at files and writes a CVS report. 
It never moves, renames, or deletes anything.

Usage (in the VSCode terminal):
    python scan.py "/Volumes/YourDrive/Sandbox"
"""

import csv
import sys
from datetime import datetime
from pathlib import Path

SKIP_FOLDERS = {'.git', '.venv', 'venv', 'site-packages', '__pycache__', 'node_modules', '.ipynb_checkpoints', '.Rproj.user'}

def scan_folder(root:Path) -> list[dict]:

    """ Walk through every file under 'root' and collect basic facts about it."""
    rows = []
    now = datetime.now()

    for path in root.rglob("*"):
        if not path.is_file() or path.name.startswith("."):
            continue
        
        if any(part in SKIP_FOLDERS for part in path.relative_to(root).parts):
            continue

        info = path.stat() 
        rows.append({
            "name": path.name,
            "extension": path.suffix.lower() or "none",
            "size_bytes": info.st_size,
            "size_mb": round(info.st_size / 1_000_000, 3),
            "modified": datetime.fromtimestamp(info.st_mtime).isoformat(timespec="seconds"),
            "created": datetime.fromtimestamp(info.st_birthtime).isoformat(timespec="seconds"),
            "folder": str(path.parent.relative_to(root)),
            "full_path": str(path),
            "age_days": (now - datetime.fromtimestamp(info.st_mtime)).days
        })
    return rows

def save_csv(rows:list[dict], out_file:Path) -> None:
    """ Write the inventory to a CSV file you can open in pandas or Excel."""
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def main() -> None:
    """ Get the folder to scan from the command line, then scan it and save a CSV report."""
    if len(sys.argv) != 2:
        print("Usage: python scan.py /path/to/folder")
        sys.exit(1)

    root = Path(sys.argv[1]).expanduser()
    if not root.is_dir():
        print(f"Error: {root} is not a folder.")
        sys.exit(1)

    print(f"Scanning {root}...")
    rows = scan_folder(root)
    if not rows:
        print("No files found.")
        return

    out_file = Path("data/inventory.csv")
    save_csv(rows, out_file)

    total_mb = sum(row["size_mb"] for row in rows)
    print(f"Found {len(rows)} files totaling {total_mb:.3f} MB.")
    print(f"Inventory saved to {out_file}.")

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["extension"]] = counts.get(row["extension"], 0) + 1
    print("\nMost common file types:")
    for ext, count in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {ext:10} {count:,}")

if __name__ == "__main__":
    main()