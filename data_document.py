import pandas as pd
import json
from pathlib import Path

base_dir = Path(__file__).resolve().parent
data_dir = base_dir / "data"

# Scrape web documentation
url = "https://github.com/synthetichealth/synthea/wiki/CSV-File-Data-Dictionary"
tables = pd.read_html(url)

# Pointers
table_index_map = {
    "allergies": 1,
    "careplans": 2,
    "conditions": 5,
    "encounters": 7,
    "immunizations": 9,
    "medications": 10,
    "observations": 11,
    "patients": 13,
    "procedures": 16
}

# Get table descriptions
tbl_desc_df = tables[0]
tbl_desc_dict = dict(zip(tbl_desc_df["File"], tbl_desc_df["Description"]))

# Collect full documentation
documentation = {}

for name, idx in table_index_map.items():
    # Grab actual file's columns and store them in a list
    path = data_dir / f"{name}.csv"
    actual_columns = [c.upper().strip() for c in pd.read_csv(path, nrows=0).columns]

    df = tables[idx]
    columns_info = []

    for _, row in df.iterrows():
        # Get the uppercase version for comparison
        doc_col_name_upper = str(row["Column Name"]).upper().strip()

        # Only add if it actually exists in the CSV
        if doc_col_name_upper in actual_columns:
            column_info = {
                "name": doc_col_name_upper,  # <--- FIX: Use the uppercase name
                "type": str(row["Data Type"]),
                "description": str(row["Description"])
            }
            # FIX: Move append INSIDE the if-statement
            columns_info.append(column_info) 
    
    documentation[name] = {
        "table_description": tbl_desc_dict.get(f"{name}.csv", "No description found"),
        "columns": columns_info
    }

with open(base_dir / "data_documentation.json", "w", encoding="utf-8") as f:
    json.dump(documentation, f, ensure_ascii=False)