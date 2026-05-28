import arcpy
import csv
import math
import os
import unicodedata


arcpy.env.overwriteOutput = True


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


def to_float(value):
    try:
        if value in ("", None):
            return None
        return float(value)
    except Exception:
        return None


def add_field_if_missing(feature_class, field_name, field_type):
    existing = {field.name.lower() for field in arcpy.ListFields(feature_class)}
    if field_name.lower() not in existing:
        arcpy.management.AddField(feature_class, field_name, field_type)


def main():
    combined_csv = arcpy.GetParameterAsText(0)
    rj_json = arcpy.GetParameterAsText(1)
    start_year = int(arcpy.GetParameterAsText(2))
    start_week = int(arcpy.GetParameterAsText(3))
    end_year = int(arcpy.GetParameterAsText(4))
    end_week = int(arcpy.GetParameterAsText(5))
    output_fc = arcpy.GetParameterAsText(6)

    start_key = start_year * 100 + start_week
    end_key = end_year * 100 + end_week

    if end_key < start_key:
        raise ValueError("End year/week must be after start year/week.")

    stats = {}
    selected_weeks = set()

    with open(combined_csv, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        reader.fieldnames = [field.lower().strip() for field in reader.fieldnames]

        for row in reader:
            year = int(float(row["year"]))
            week = int(float(row["week"]))
            key = year * 100 + week

            if key < start_key or key > end_key:
                continue

            municipio_norm = corrected_name(row["municipio"])
            selected_weeks.add((year, week))

            if municipio_norm not in stats:
                stats[municipio_norm] = {
                    "sum_cases": 0.0,
                    "rainfall_sum": 0.0,
                    "rainfall_count": 0,
                    "temperature_sum": 0.0,
                    "temperature_count": 0,
                    "humidity_sum": 0.0,
                    "humidity_count": 0,
                    "idhm_sum": 0.0,
                    "idhm_count": 0,
                    "population_sum": 0.0,
                    "population_count": 0,
                }

            item = stats[municipio_norm]

            cases = to_float(row.get("cases"))
            if cases is not None:
                item["sum_cases"] += cases

            for field in ["rainfall", "temperature", "humidity", "idhm", "population"]:
                value = to_float(row.get(field))
                if value is not None:
                    item[f"{field}_sum"] += value
                    item[f"{field}_count"] += 1

    if not selected_weeks:
        raise ValueError("No records found for the selected year/week range.")

    week_count = len(selected_weeks)
    years_equiv = week_count / 52.1775

    temp_fc = os.path.join(arcpy.env.scratchGDB, "rj_boundaries_temp")
    if arcpy.Exists(temp_fc):
        arcpy.management.Delete(temp_fc)

    arcpy.conversion.JSONToFeatures(rj_json, temp_fc, "POLYGON")

    if arcpy.Exists(output_fc):
        arcpy.management.Delete(output_fc)

    arcpy.management.CopyFeatures(temp_fc, output_fc)

    fields_to_add = [
        ("sum_cases", "DOUBLE"),
        ("annual_avg_cases", "DOUBLE"),
        ("cases_per_100k", "DOUBLE"),
        ("annual_cases_100k", "DOUBLE"),
        ("log_cases_100k", "DOUBLE"),
        ("avg_rainfall", "DOUBLE"),
        ("sum_rainfall", "DOUBLE"),
        ("avg_temperature", "DOUBLE"),
        ("avg_humidity", "DOUBLE"),
        ("avg_idhm", "DOUBLE"),
        ("avg_population", "DOUBLE"),
        ("start_year", "LONG"),
        ("start_week", "LONG"),
        ("end_year", "LONG"),
        ("end_week", "LONG"),
        ("week_count", "LONG"),
        ("years_equiv", "DOUBLE"),
    ]

    for field_name, field_type in fields_to_add:
        add_field_if_missing(output_fc, field_name, field_type)

    update_fields = [
        "NOME",
        "sum_cases",
        "annual_avg_cases",
        "cases_per_100k",
        "annual_cases_100k",
        "log_cases_100k",
        "avg_rainfall",
        "sum_rainfall",
        "avg_temperature",
        "avg_humidity",
        "avg_idhm",
        "avg_population",
        "start_year",
        "start_week",
        "end_year",
        "end_week",
        "week_count",
        "years_equiv",
    ]

    missing_matches = []

    with arcpy.da.UpdateCursor(output_fc, update_fields) as cursor:
        for row in cursor:
            municipio_norm = corrected_name(row[0])
            item = stats.get(municipio_norm)

            if not item:
                missing_matches.append(row[0])
                row[1:] = [None, None, None, None, None, None, None, None, None, None,
                           start_year, start_week, end_year, end_week, week_count, years_equiv]
                cursor.updateRow(row)
                continue

            sum_cases = item["sum_cases"]
            avg_population = (
                item["population_sum"] / item["population_count"]
                if item["population_count"] else None
            )

            annual_avg_cases = sum_cases / years_equiv if years_equiv > 0 else None

            cases_per_100k = (
                sum_cases / avg_population * 100000
                if avg_population and avg_population > 0 else None
            )

            annual_cases_100k = (
                annual_avg_cases / avg_population * 100000
                if annual_avg_cases is not None and avg_population and avg_population > 0 else None
            )

            log_cases_100k = (
                math.log1p(cases_per_100k)
                if cases_per_100k is not None and cases_per_100k >= 0 else None
            )

            avg_rainfall = (
                item["rainfall_sum"] / item["rainfall_count"]
                if item["rainfall_count"] else None
            )
            avg_temperature = (
                item["temperature_sum"] / item["temperature_count"]
                if item["temperature_count"] else None
            )
            avg_humidity = (
                item["humidity_sum"] / item["humidity_count"]
                if item["humidity_count"] else None
            )
            avg_idhm = (
                item["idhm_sum"] / item["idhm_count"]
                if item["idhm_count"] else None
            )

            row[1] = sum_cases
            row[2] = annual_avg_cases
            row[3] = cases_per_100k
            row[4] = annual_cases_100k
            row[5] = log_cases_100k
            row[6] = avg_rainfall
            row[7] = item["rainfall_sum"]
            row[8] = avg_temperature
            row[9] = avg_humidity
            row[10] = avg_idhm
            row[11] = avg_population
            row[12] = start_year
            row[13] = start_week
            row[14] = end_year
            row[15] = end_week
            row[16] = week_count
            row[17] = years_equiv

            cursor.updateRow(row)

    arcpy.AddMessage(f"Created: {output_fc}")
    arcpy.AddMessage(f"Selected weeks: {week_count}")
    arcpy.AddMessage(f"Equivalent years: {years_equiv:.2f}")
    arcpy.AddMessage(f"Missing matches: {missing_matches}")


if __name__ == "__main__":
    main()