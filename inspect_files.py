from pathlib import Path
import pandas as pd

data_folder=Path("data/raw")

csv_files=sorted(data_folder.glob("*.csv"))

print("HarvestIQ - Monthly File Row Counts")
print("-"*45)

for file in csv_files:
    df=pd.read_csv(file)
    print(f"{file.name}: {len(df)} rows")

print("-"*45)
print(f"Total files found :{len(csv_files)}")