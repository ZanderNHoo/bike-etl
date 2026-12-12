import os
import sys
import time

import pandas as pd

INPUT_FILE = "data/day.csv"
OUTPUT_FILE = "output/monthly_rentals.csv"
COUNT_COLS = ["casual", "registered", "cnt"]




def extract(path):
    df = pd.read_csv(path)
    needed = ["instant", "dteday"] + COUNT_COLS
    for col in needed:
        if col not in df.columns:
            raise ValueError(f"{path} is missing column {col}")
    return df



def transform(df):
    df = df.copy()
    df["dteday"] = pd.to_datetime(df["dteday"], errors="coerce")
    df[COUNT_COLS] = df[COUNT_COLS].apply(pd.to_numeric, errors="coerce")

    df = df.drop_duplicates(subset="instant")

    valid = df["dteday"].notna() & df[COUNT_COLS].notna().all(axis=1) & (df["cnt"] >= 0)
    num_rejected = int((~valid).sum())
    df = df[valid].copy()

    df["year_month"] = df["dteday"].dt.strftime("%Y-%m")

    monthly = df.groupby("year_month").agg(
        casual=("casual", "sum"),
        registered=("registered", "sum"),
        total_rentals=("cnt", "sum"),
    ).reset_index()

    for col in ["casual", "registered", "total_rentals"]:
        monthly[col] = monthly[col].astype(int)

    return monthly, num_rejected

def load(df, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def load_to_mongo(df, uri):
    from pymongo import MongoClient

    client = MongoClient(uri)
    collection = client["bike_etl"]["monthly_rentals"]
    collection.delete_many({})
    collection.insert_many(df.to_dict("records"))
    client.close()
    return len(df)



def main(input_path=INPUT_FILE, output_path=OUTPUT_FILE):
    start = time.time()

    raw = extract(input_path)
    monthly, num_rejected = transform(raw)
    load(monthly, output_path)

    mongo_uri = os.environ.get("MONGO_URI")
    if mongo_uri:
        load_to_mongo(monthly, mongo_uri)
        print(f"loaded {len(monthly)} rows into MongoDB")

    print(f"records read: {len(raw)}")
    print(f"records rejected: {num_rejected}")
    print(f"records written: {len(monthly)}")
    print(f"elapsed time: {time.time() - start:.2f}s")
    return monthly



if __name__ == "__main__":
    if len(sys.argv) == 3:
        main(sys.argv[1], sys.argv[2])
    else:
        main()