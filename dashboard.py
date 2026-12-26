"""
Downloads Doctor - Session 4: an interactive dashboard of the scan results

Usage:
    streamlit run dashboard.py
(Run scan.py and duplicates.py first)
"""

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Downloads Doctor", layout='wide')

@st.cache_data
def load_data():
    """Load the inventory and duplicates files."""

    inv = pd.read_csv('data/inventory.csv')
    dup = pd.read_csv('data/duplicates.csv')
    return inv, dup

inv,dup = load_data()

st.title("Downloads Doctor")
st.caption("A snapshot of what's taking up space in your folder")

# Sidebar filter
all_types = sorted(inv['extension'].unique())
top_types = inv.groupby('extension')['size_mb'].sum().nlargest(10).index.tolist()

st.sidebar.header("Filters")
selected = st.sidebar.multiselect("File types", options=all_types, default=top_types)

if not selected:
    st.warning("Pick at least one file type in the sidebar.")
    st.stop()

inv = inv[inv['extension'].isin(selected)]
dup = dup[dup['extension'].isin(selected)]

# Make headline numbers
col1, col2, col3, col4 = st.columns(4)
total_files = len(inv)
storage_gb = inv['size_mb'].sum()/1_000
num_duplicates = dup['hash'].nunique()
extras = dup[dup.duplicated(subset='hash')]
wasted_mb = extras['size_mb'].sum()

col1.metric("Total files", f"{total_files:,}")
col2.metric("Total storage", f"{storage_gb:.1f} GB")
col3.metric("Duplicate files", f"{num_duplicates:,}")
col4.metric("Wasted space", f"{wasted_mb:.1f} MB")

# Storage by file type chart
st.subheader("Storage by file type")
storage_by_type = inv.groupby('extension')['size_mb'].sum().sort_values(ascending=False).head(10)
st.bar_chart(storage_by_type, x_label="File type", y_label="Size(MB)")

# Biggest and oldest files
left, right = st.columns(2)
largest_files = inv.nlargest(10, "size_mb")[['name', 'size_mb', 'folder']]
oldest_files = inv.nlargest(10, "age_days")[['name', 'age_days', 'folder']]
left.subheader("Largest files (MB)")
left.dataframe(largest_files, hide_index=True)
right.subheader("Oldest files (days)")
right.dataframe(oldest_files, hide_index=True)

# Duplicates table
st.subheader("Duplicates Table")
duplicates_table = dup[['name', 'folder', 'size_mb', 'hash']]
duplicates_table = duplicates_table.assign(hash=dup['hash'].str[:8])
st.dataframe(duplicates_table, hide_index=True)