# Downloads Doctor

A Python tool that scans a messy folder (like Downloads), catalogs every file, and helps find clutter, duplicates and wasted storage.

I built this because my own Downloads folder had become impossible to navigate: duplicate files saved in different places, screenshots with meaningless names, and documents I couldn't find without remembering the exact file name. Downloads Doctor is the first step toward a larger personal project: an AI-powered system that organizes files automatically and lets you search them by what they contain.

## Features

- [x] **Folder scanner:** walks through a folder and all its subfolders and records each file's name, type, size, creation date, last-modified date, age in days and location
- [x] **Inventory export:** saves the results as a CSV file for analysis
- [ ] **Storage analysis:** explores file types, sizes and ages with pandas and charts
- [ ] **Duplicate finder:** detects identical files by comparing their contents (hashing), not just their names
- [ ] **Dashboard:** an interactive Streamlit page summarizing the results
- [ ] **AI folder suggestions:** uses an LLM to suggest categories and folder names for files

## How it works

`scan.py` uses Python's `pathlib` to search the folder recursively with `rglob("*")`. It skips subfolders and hidden system files (like `.DS_Store`), reads each file's details from the operating system, and writes one row per file to `data/inventory.csv`.

The scanner is **read-only**: it never moves, renames or deletes anything.

## Getting started

### Requirements

- Python 3.12
- pandas, matplotlib, jupyter and streamlit (for the analysis and dashboard steps)

### Setup

```bash
conda create -n doctor python=3.12 pandas matplotlib jupyter streamlit
conda activate doctor
```

### Run a scan

```bash
python scan.py "/path/to/your/folder"
```

Example output:

```
Scanning /path/to/your/folder...
Found 1,234 files totaling 9,100.000 MB.
Inventory saved to data/inventory.csv.

Most common file types:
  .pdf       412
  .png       318
  .docx       97
```

> **Tip:** test on a copy of your files first, for example a `sandbox` folder on an external drive.

## Inventory columns

| Column | Description |
|---|---|
| `name` | File name |
| `extension` | File type, such as `.pdf` |
| `size_mb` | Size in megabytes |
| `modified` | When the file was last changed |
| `created` | When the file was created |
| `folder` | Subfolder it sits in, relative to the scanned folder |
| `full_path` | Complete location of the file |
| `age_days` | Days since the file was last modified |

## Results

*Coming soon: what the analysis revealed about my own Downloads folder (file counts, biggest space users, duplicate storage).*

## Privacy

The `data/` folder is excluded from Git in `.gitignore`, so inventories of personal files are never uploaded.

## Built with

Python · pathlib · pandas · matplotlib · Streamlit · Git

## What's next

- Duplicate detection with SHA-256 file hashing
- A Streamlit dashboard
- Rule-based categorization and a dry-run cleanup plan
- LLM-suggested folder names
- Semantic search across documents by their contents
