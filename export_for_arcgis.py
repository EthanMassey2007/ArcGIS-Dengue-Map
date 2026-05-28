import geopandas as gpd
import pandas as pd
import unicodedata
import math
import os


BASE_DIR = os.path.dirname(__file__)  # points to arcgis_output/
DATA_DIR = os.path.join(BASE_DIR, "data")

geojson_file = os.path.join(DATA_DIR, "RJ.json")
COMBINED_FILE = os.path.join(DATA_DIR, "complete_combined_datasets.csv")
output_file = os.path.join(DATA_DIR, "rj_weekly_metrics.geojson")


def normalize_name(name):
    if not isinstance(name, str):
        return ""
    name = unicodedata.normalize("NFKD", name).encode("ASCII", "ignore").decode("ASCII")
    return name.lower().replace("-", " ").strip()


name_corrections = {
    "parati": "paraty",
    "trajanode morais": "trajano de moraes",
    "trajano de morais": "trajano de moraes",
}


def corrected_name(name):
    norm = normalize_name(name)
    return normalize_name(name_corrections.get(norm, norm))


geo = gpd.read_file(geojson_file)
geo["municipio_norm"] = geo["NOME"].apply(corrected_name)

weekly = pd.read_csv(COMBINED_FILE, encoding="utf-8-sig")
weekly.columns = [c.lower().strip() for c in weekly.columns]
weekly["municipio_norm"] = weekly["municipio"].apply(corrected_name)

required = {
    "municipio",
    "year",
    "week",
    "cases",
    "humidity",
    "idhm",
    "population",
    "rainfall",
    "temperature",
}

missing = required.difference(weekly.columns)
if missing:
    raise ValueError(f"Missing columns in combined dataset: {sorted(missing)}")

weekly["cases"] = pd.to_numeric(weekly["cases"], errors="coerce").fillna(0)

for column in ["humidity", "idhm", "population", "rainfall", "temperature"]:
    weekly[column] = pd.to_numeric(weekly[column], errors="coerce")

weekly["log_cases"] = weekly["cases"].apply(lambda x: math.log1p(max(x, 0)))

weekly["cases_per_100k"] = weekly.apply(
    lambda row: (row["cases"] / row["population"] * 100000)
    if pd.notna(row["population"]) and row["population"] > 0
    else None,
    axis=1,
)

weekly["log_cases_per_100k"] = weekly["cases_per_100k"].apply(
    lambda x: math.log1p(x) if pd.notna(x) and x >= 0 else None
)

weekly["year"] = pd.to_numeric(weekly["year"], errors="coerce").astype("Int64")
weekly["week"] = pd.to_numeric(weekly["week"], errors="coerce").astype("Int64")
weekly = weekly.dropna(subset=["year", "week", "municipio_norm"])

weekly["year"] = weekly["year"].astype(int)
weekly["week"] = weekly["week"].astype(int)

out = geo.merge(weekly, on="municipio_norm", how="inner")

out["week_date"] = pd.to_datetime(
    out["year"].astype(str) + "-W" + out["week"].astype(str).str.zfill(2) + "-1",
    format="%G-W%V-%u",
    errors="coerce",
)

out = out.to_crs(epsg=4326)
out.to_file(output_file, driver="GeoJSON")

missing_boundary_matches = sorted(set(weekly["municipio_norm"]) - set(geo["municipio_norm"]))

print(f"Saved {output_file}")
print(f"Rows: {len(out)}")
print(f"Municipalities: {out['NOME'].nunique()}")
print(f"Years: {out['year'].min()}-{out['year'].max()}")
print(f"Missing boundary matches: {missing_boundary_matches}")
print("Added fields: cases_per_100k, log_cases_per_100k")