
from pathlib import Path
import duckdb
import pandas as pd

data_folder = Path("data/raw")
database_path = "data/harvestiq.duckdb"

files = sorted(data_folder.glob("*.csv"))

if not files:
    raise FileNotFoundError("No CSV files found in data/raw")

# Connect to DuckDB
conn = duckdb.connect(database_path)

load_records = []

for index, file in enumerate(files):

    if index == 0:
        # Create the raw table using the first CSV file
        conn.execute("""
            CREATE OR REPLACE TABLE raw_transactions AS
            SELECT *, ? AS source_file
            FROM read_csv_auto(?, all_varchar=true)
        """, [file.name, str(file)])

    else:
        # Add the remaining CSV files
        conn.execute("""
            INSERT INTO raw_transactions
            SELECT *, ? AS source_file
            FROM read_csv_auto(?, all_varchar=true)
        """, [file.name, str(file)])

    # Count rows loaded from this file
    loaded_rows = conn.execute("""
        SELECT COUNT(*)
        FROM raw_transactions
        WHERE source_file = ?
    """, [file.name]).fetchone()[0]

    load_records.append({
        "file_name": file.name,
        "loaded_rows": loaded_rows
    })

# Save the load log
load_log = pd.DataFrame(load_records)
load_log.to_csv("data/load_log.csv", index=False)

# Show final results
total_loaded = conn.execute(
    "SELECT COUNT(*) FROM raw_transactions"
).fetchone()[0]

print("DuckDB loading completed!")
print(load_log.to_string(index=False))
print(f"\nTotal files loaded: {len(files)}")
print(f"Total rows loaded: {total_loaded}")
print("Saved: data/load_log.csv")
print("Database: data/harvestiq.duckdb")

conn.close()
