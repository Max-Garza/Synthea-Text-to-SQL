import duckdb
from pathlib import Path

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

con = duckdb.connect("data.duckdb")

csv_files = list(data_dir.glob("*.csv"))

for csv_file in csv_files:
    table_name = csv_file.stem
    
    # 1. Create the table without 'normalize_names'
    # This prevents 'first' becoming '_first'
    query = f"""
    CREATE OR REPLACE TABLE {table_name} AS 
    SELECT * FROM read_csv_auto(
        '{csv_file.as_posix()}', 
        ignore_errors=True, 
        sample_size=-1
    );
    """
    con.execute(query)

    # 2. Force all columns to UPPERCASE
    # We fetch the current column names from the newly created table
    columns = con.execute(f"PRAGMA table_info('{table_name}')").fetchall()
    
    for col in columns:
        old_name = col[1]
        new_name = old_name.upper()
        
        # Only rename if the casing actually needs to change
        if old_name != new_name:
            # We use double quotes around names to safely handle keywords like "FIRST"
            con.execute(f'ALTER TABLE {table_name} RENAME COLUMN "{old_name}" TO "{new_name}";')

    print(f"✅ Created and Uppercased table: {table_name}")

con.close()