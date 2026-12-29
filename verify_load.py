
from pathlib import Path
import hashlib
import pandas as pd

manifest = pd.read_csv("data/source_manifest_before.csv")
load_log = pd.read_csv("data/load_log.csv")

results = []

for _, row in manifest.iterrows():
    file_path = Path("data/raw") / row["file_name"]

    current_checksum = hashlib.sha256(
        file_path.read_bytes()
    ).hexdigest()

    loaded = load_log.loc[
        load_log["file_name"] == row["file_name"],
        "loaded_rows"
    ].iloc[0]

    results.append({
        "file_name": row["file_name"],
        "original_rows": row["original_rows"],
        "loaded_rows": loaded,
        "row_difference": row["original_rows"] - loaded,
        "checksum_matches": (
            row["checksum_before"] == current_checksum
        )
    })

report = pd.DataFrame(results)

report.to_csv("data/reconciliation_report.csv", index=False)

print(report.to_string(index=False))

print("\nTotal original rows:", report["original_rows"].sum())
print("Total loaded rows:", report["loaded_rows"].sum())
print("All row counts match:", (report["row_difference"] == 0).all())
print("All checksums match:", report["checksum_matches"].all())
print("Saved: data/reconciliation_report.csv")
