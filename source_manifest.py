
from pathlib import Path
import hashlib
import pandas as pd

data_folder = Path("data/raw")

records = []

for file in sorted(data_folder.glob("*.csv")):
    df = pd.read_csv(file)

    checksum = hashlib.sha256(file.read_bytes()).hexdigest()

    records.append({
        "file_name": file.name,
        "original_rows": len(df),
        "checksum_before": checksum
    })

manifest = pd.DataFrame(records)

manifest.to_csv("data/source_manifest_before.csv", index=False)

print("Source file record created successfully!")
print(manifest[["file_name", "original_rows"]].to_string(index=False))
print(f"\nTotal files: {len(manifest)}")
print(f"Total rows: {manifest['original_rows'].sum()}")
print("\nSaved: data/source_manifest_before.csv")
