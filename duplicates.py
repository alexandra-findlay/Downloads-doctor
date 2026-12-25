"""
Downloads Doctor - Session 3: find duplicate files by comparing their contents.

READ ONLY: reports duplicates, never deletes anything.

Usage: 
    python duplicates.py
(Run scan.py first so data/inventory.csv exists)
"""
import hashlib
import pandas as pd

def file_hash(path:str) -> str:
    """ Return a SHA-256 fingerprint of a file's contents"""

    hasher = hashlib.sha256()
    try:
        with open (path, 'rb') as f:
            while chunk := f.read(1_000_000):
                hasher.update(chunk)
    except OSError:
        return None
    return hasher.hexdigest()

def find_duplicates(df:pd.DataFrame) -> pd.DataFrame:
    """Return only the rows that belong to a group of identical files, with a 'hash' column"""
    df = df[df['size_bytes'] > 0]
    df = df[df.duplicated(subset="size_bytes", keep=False)]
    df['hash'] = df['full_path'].apply(file_hash)
    unread_files = df['hash'].isna().sum()
    if unread_files > 0:
        print(f'Skipped {unread_files} files that could not be read')
    df = df.dropna(subset='hash')
    df = df[df.duplicated(subset='hash', keep=False)]
    return df.sort_values('hash')

def main() -> None:
    df = pd.read_csv("data/inventory.csv")
    dupes = find_duplicates(df)

    if dupes.empty:
        print ("No duplicates found")
        return
    groups = dupes['hash'].nunique()
    extra_copies = len(dupes) - groups
    extras = dupes[dupes.duplicated(subset='hash')]
    wasted_mb = extras["size_bytes"].sum() / 1_000_000

    print(f'Found {groups} files with duplicates ({extra_copies} extra copies).')
    print(f'Wasted space : {wasted_mb} MB')

    dupes.to_csv('data/duplicates.csv', index=False)
    print("Full list saved to data/duplicates.csv")
    # later summarize the 5 groups wasting the most space

if __name__ == "__main__":
    main()


