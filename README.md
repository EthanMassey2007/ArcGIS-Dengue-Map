# ArcGIS Dengue Map

This repo is for the ArcGIS Pro version of my dengue map for municipalities in the state of Rio de Janeiro, Brazil.

I originally had this working as a Python/Folium app where I could choose a year, week, and metric from dropdowns. The goal here was to move the same data into ArcGIS Pro so the map could look better and be easier to use for layouts, legends, scale bars, north arrows, exported figures, and range summaries.

There are two main things this repo helps me do:

1. Make a weekly ArcGIS layer that works with the ArcGIS Pro Time Slider.
2. Make a range-summary layer where I can choose a start week and end week, then get totals or averages for that whole time range.

## Folder Structure

The repo should look like this:

```text
ArcGIS-Dengue-Map/
  data/
    RJ.json
    complete_combined_datasets.csv
    rj_weekly_metrics.geojson  <-- generated locally, not stored in GitHub if too large
  export_for_arcgis.py
  range_summary_for_arcgis.py
  README.md
```

## What The Files Are

`data/RJ.json`

This is the municipality boundary file. It has the polygons for the municipalities in Rio de Janeiro. The municipality name field in this file is called:

```text
NOME
```

`data/complete_combined_datasets.csv`

This is the cleaned combined data file. It has one row for each municipality, year, and week.

It should have these columns:

```text
municipio,year,week,cases,humidity,idhm,population,rainfall,temperature
```

`data/rj_weekly_metrics.geojson`

This is the GeoJSON that gets made by `export_for_arcgis.py`. This is the file I convert in ArcGIS Pro using `JSON To Features`.

This file can be too large for GitHub, so it is okay if it is not in the repo. If it is missing, I just need to run:

```bash
python3 export_for_arcgis.py
```

and the script will recreate it at:

```text
data/rj_weekly_metrics.geojson
```

`export_for_arcgis.py`

This script combines the municipality polygons from `RJ.json` with the weekly data from `complete_combined_datasets.csv`. It also creates useful extra fields like cases per 100k and log cases per 100k.

`range_summary_for_arcgis.py`

This is the ArcGIS Pro script tool. It lets me pick a start year/week and end year/week, then creates a new summary layer with total cases, annual average cases, cases per 100k, annual cases per 100k, and climate averages.

## Programs I Need

On my Mac:

- Python
- pandas
- geopandas

On my Windows laptop:

- ArcGIS Pro

I should keep the ArcGIS files somewhere local, like:

```text
C:\GISData
```

OneDrive gave me sync issues before, so it is better not to work directly out of OneDrive if ArcGIS is acting weird.

## Why I Made A Combined CSV

The original Folium app used separate CSV files:

```text
cases.csv
temperature.csv
humidity.csv
rainfall.csv
population.csv
idhm.csv
```

For ArcGIS, it is easier to use one corrected file:

```text
complete_combined_datasets.csv
```

That way all the values are already together in one table before joining them to the municipality polygons.

## Important Fields

The original fields are:

```text
cases
humidity
idhm
population
rainfall
temperature
```

The script also adds:

```text
log_cases
cases_per_100k
log_cases_per_100k
week_date
```

`cases_per_100k` is:

```text
cases / population * 100000
```

`log_cases_per_100k` is:

```text
log(1 + cases_per_100k)
```

`week_date` is the date field ArcGIS uses for the Time Slider.

## Which Case Field Should I Use?

For comparing municipalities, the best main field is usually:

```text
cases_per_100k
```

Raw cases can be useful, but they are affected by population size. A big city will usually have more cases just because more people live there.

If the whole map looks almost the same color, use:

```text
log_cases_per_100k
```

That still adjusts for population, but it reduces the effect of extreme values.

## Step 1: Generate The Weekly GeoJSON

Run this on the Mac when I need to create or recreate the weekly GeoJSON.

This step is required if `data/rj_weekly_metrics.geojson` is not in the repo because the file was too large for GitHub.

From inside the repo folder:

```bash
python3 export_for_arcgis.py
```

If I need to use the virtual environment directly:

```bash
/Users/ethanmassey/VS_Code_Test/.venv/bin/python export_for_arcgis.py
```

Good output should look like this:

```text
Saved .../data/rj_weekly_metrics.geojson
Rows: 143104
Municipalities: 92
Years: 2010-2025
Missing boundary matches: []
Added fields: cases_per_100k, log_cases_per_100k
```

The most important line is:

```text
Missing boundary matches: []
```

That means every municipality in the CSV matched a municipality in the boundary file.

## Step 2: Move The Files To Windows

Copy the repo, or at least these files, to the Windows laptop:

```text
data/RJ.json
data/complete_combined_datasets.csv
data/rj_weekly_metrics.geojson
range_summary_for_arcgis.py
```

I should put them somewhere simple, like:

```text
C:\GISData\ArcGIS-Dengue-Map
```

## Step 3: Make A New ArcGIS Pro Project

1. Open ArcGIS Pro.
2. Click `New Project`.
3. Choose `Map`.
4. Name the project something like:

```text
RJ_Dengue_Map
```

5. Save it somewhere easy to find.
6. Click `Create`.

## Step 4: Add The Weekly GeoJSON To ArcGIS Pro

ArcGIS Pro may not show `.json` or `.geojson` files through normal Add Data. The thing that worked was using the `JSON To Features` tool.

1. Click the `Analysis` tab.
2. Click `Tools`.
3. Search:

```text
JSON To Features
```

4. Open `JSON To Features`.
5. For `Input JSON File`, choose:

```text
rj_weekly_metrics.geojson
```

If it does not show up, paste the full path directly, for example:

```text
C:\GISData\ArcGIS-Dengue-Map\data\rj_weekly_metrics.geojson
```

6. For `Output Features`, save it in the project geodatabase as:

```text
rj_weekly_metrics
```

7. For `Geometry Type`, choose:

```text
Polygon
```

8. Click `Run`.

The Rio de Janeiro municipality polygons should appear on the map.

## Step 5: Enable Time On The Weekly Layer

1. In the `Contents` pane, right-click:

```text
rj_weekly_metrics
```

2. Click `Properties`.
3. Click `Time`.
4. For `Layer Time`, choose:

```text
Each feature has a single time field
```

5. For `Time Field`, choose:

```text
week_date
```

6. Click `OK`.

Now the Time Slider should appear.

## Step 6: Use The Time Slider Correctly

The Time Slider controls which week or range of weeks is visible.

For the normal weekly map, I want it to show one week at a time.

If I make the slider window longer, ArcGIS will show multiple weekly records at once. It does not automatically sum them. It just filters which records are visible.

So:

```text
Time Slider = good for week-by-week viewing
Range Summary Tool = good for total cases over a selected range
```

## Step 7: Style The Weekly Layer

1. In the `Contents` pane, right-click:

```text
rj_weekly_metrics
```

2. Click `Symbology`.
3. Change the symbology type to:

```text
Graduated Colors
```

4. Pick a field, such as:

```text
cases
log_cases
cases_per_100k
log_cases_per_100k
temperature
humidity
rainfall
idhm
```

Good disease fields:

```text
cases_per_100k
log_cases_per_100k
```

5. Use 5 or 7 classes.
6. Try `Natural Breaks (Jenks)`.
7. If everything looks too similar, try `Quantile`.

Good color ideas:

```text
Cases: yellow/orange/red
Temperature: yellow/orange/red
Humidity: light blue/dark blue
Rainfall: light blue/dark blue or purple
IDHM: light to dark single-color ramp
```

## Step 8: Pick A Basemap

For this map, a simple basemap is better because the municipality colors are the main thing.

Good options:

```text
Light Gray Canvas
Human Geography Light
```

To change it:

1. Click the `Map` tab.
2. Click `Basemap`.
3. Choose `Light Gray Canvas` or `Human Geography Light`.

`World Topographic Map` and `World Hillshade` are not wrong, but they can make the map look busy.

## Weekly Layer vs Range Summary Layer

Use `rj_weekly_metrics` for:

```text
week-by-week maps
Time Slider maps
quick metric switching
```

Use `rj_range_summary` for:

```text
total cases over a selected range
average annual cases
cases per 100k over a range
annual cases per 100k
average temperature/humidity/IDHM over a range
rainfall over a range
```

Only one of these should usually be visible at a time because they cover the same municipalities.

Weekly map:

```text
[x] rj_weekly_metrics
[ ] rj_range_summary
```

Range summary map:

```text
[ ] rj_weekly_metrics
[x] rj_range_summary
```

## Step 9: Add The Range Summary Script Tool

This is the tool that lets me choose a start year/week and end year/week inside ArcGIS Pro.

It creates a layer called something like:

```text
rj_range_summary
```

### Open The Catalog Pane

1. Click the `View` tab.
2. Click:

```text
Catalog Pane
```

The Catalog pane usually opens on the right.

### Create A Toolbox

1. In the Catalog pane, expand `Toolboxes`.
2. Right-click in the toolbox area.
3. Click `New Toolbox`.
4. Name it:

```text
Dengue_Tools
```

### Create The Script Tool

1. Right-click `Dengue_Tools`.
2. Click:

```text
New > Script
```

3. On the first page, use:

```text
Name: Range_Summary_Map
Label: Range Summary Map
Summary: Creates a range summary dengue map by municipality.
Description: Aggregates weekly dengue data over a selected year/week range.
```

Important: `Name` cannot have spaces. `Label` can have spaces.

4. Click `Next`.

### Choose The Python File

On the `Execution` page, choose:

```text
range_summary_for_arcgis.py
```

If ArcGIS does not show the file:

1. Open File Explorer.
2. Find `range_summary_for_arcgis.py`.
3. Hold `Shift` and right-click it.
4. Click `Copy as path`.
5. Paste the path into ArcGIS Pro.

Example path:

```text
C:\GISData\ArcGIS-Dengue-Map\range_summary_for_arcgis.py
```

### Add The Parameters

Add these in this exact order:

| Order | Label | Name | Data Type | Direction |
| --- | --- | --- | --- | --- |
| 0 | Combined CSV | combined_csv | File | Input |
| 1 | RJ JSON | rj_json | File | Input |
| 2 | Start Year | start_year | Long | Input |
| 3 | Start Week | start_week | Long | Input |
| 4 | End Year | end_year | Long | Input |
| 5 | End Week | end_week | Long | Input |
| 6 | Output Feature Class | output_feature_class | Feature Class | Output |

The parameter name `combined_csv` does not need to match the real CSV filename. When I run the tool, I still select:

```text
complete_combined_datasets.csv
```

After the parameters are added, click `Finish`.

## Step 10: Run The Range Summary Tool

1. In the Catalog pane, expand:

```text
Dengue_Tools
```

2. Double-click:

```text
Range Summary Map
```

3. Fill in the inputs.

Combined CSV:

```text
C:\GISData\ArcGIS-Dengue-Map\data\complete_combined_datasets.csv
```

RJ JSON:

```text
C:\GISData\ArcGIS-Dengue-Map\data\RJ.json
```

Example range:

```text
Start Year: 2015
Start Week: 1
End Year: 2020
End Week: 52
```

Output Feature Class:

```text
rj_range_summary
```

It is best to save this inside the project geodatabase, something like:

```text
C:\Users\masse\Documents\ArcGIS\Projects\RJ_Dengue_Map\RJ_Dengue_Map.gdb\rj_range_summary
```

4. Click `Run`.

The first run creates the layer. After that, I can reuse the same output feature class and just change the dates.

## Step 11: Fields Made By The Range Summary Tool

The range summary layer has one polygon per municipality.

It creates these fields:

```text
sum_cases
annual_avg_cases
cases_per_100k
annual_cases_100k
log_cases_100k
avg_rainfall
sum_rainfall
avg_temperature
avg_humidity
avg_idhm
avg_population
start_year
start_week
end_year
end_week
week_count
years_equiv
```

Use `sum_cases` for:

```text
total cases over the selected range
```

Use `annual_avg_cases` for:

```text
average cases per year over the selected range
```

Use `cases_per_100k` for:

```text
total selected-range cases per 100,000 people
```

Use `annual_cases_100k` for:

```text
average annual cases per 100,000 people
```

Use `log_cases_100k` when:

```text
the map is too skewed and most municipalities look the same color
```

## Step 12: Style The Range Summary Layer

1. In the `Contents` pane, right-click:

```text
rj_range_summary
```

2. Click `Symbology`.
3. Choose:

```text
Graduated Colors
```

4. Pick one of these fields:

```text
sum_cases
annual_avg_cases
cases_per_100k
annual_cases_100k
log_cases_100k
```

Good default choices:

```text
annual_cases_100k
log_cases_100k
```

5. Use 5 or 7 classes.
6. Try `Natural Breaks (Jenks)`.
7. Try `Quantile` if the colors are not useful.

## Important Note About Normalization

ArcGIS normalization usually means dividing one field by another field.

So this is not a good idea:

```text
Field = cases
Normalization = year
```

That would basically divide cases by 2015, 2016, 2020, etc. That is not the same as cases per year.

If I want total cases per year over a range, I should use:

```text
annual_avg_cases
```

If I want population-normalized annual cases, I should use:

```text
annual_cases_100k
```

If I want the log-transformed population-normalized range map, I should use:

```text
log_cases_100k
```

## What To Do If The Whole Map Turns Tan

That usually means ArcGIS is showing a polygon layer with default symbology.

In the `Contents` pane, turn off the layer I am not using.

For weekly viewing:

```text
[x] rj_weekly_metrics
[ ] rj_range_summary
```

For range summaries:

```text
[ ] rj_weekly_metrics
[x] rj_range_summary
```

Then style the visible layer with `Symbology`.

## Making A Final Layout

For a finished map:

1. Click `Insert`.
2. Click `New Layout`.
3. Choose a page size.
4. Insert a `Map Frame`.
5. Add:

```text
Title
Legend
Scale Bar
North Arrow
Date range text
Data source text
```

Good title examples:

```text
Dengue Cases Per 100,000 People, Rio de Janeiro Municipalities
Average Annual Dengue Cases Per 100,000 People, 2015-2020
Log-Transformed Dengue Cases Per 100,000 People
```

## Troubleshooting

### ArcGIS Does Not Show The JSON Or GeoJSON File

Use:

```text
Analysis > Tools > JSON To Features
```

instead of normal `Add Data`.

### OneDrive Has Sync Errors

Move the files to a local folder like:

```text
C:\GISData
```

### A Municipality Has No Color

Check the script output. It should say:

```text
Missing boundary matches: []
```

The scripts already correct these name mismatches:

```text
parati -> paraty
trajano de morais -> trajano de moraes
trajanode morais -> trajano de moraes
```

### The Map Looks Like One Color

Try:

```text
log_cases_per_100k
```

for the weekly layer, or:

```text
log_cases_100k
```

for the range summary layer.

Also try `Quantile` classification.

### The Range Summary Tool Does Not Refresh

Try:

1. Turn the layer off and back on.
2. Right-click the layer and click `Zoom To Layer`.
3. Rerun the tool using the same output feature class.

### The Script Tool Name Cannot Have Spaces

Use this:

```text
Name: Range_Summary_Map
Label: Range Summary Map
```

## Full Rebuild Checklist

If I ever need to redo the whole thing:

1. Make sure these files exist:

```text
data/RJ.json
data/complete_combined_datasets.csv
```

2. Run:

```bash
python3 export_for_arcgis.py
```

3. Copy the repo to Windows.
4. Open ArcGIS Pro.
5. Create a new Map project.
6. Go to:

```text
Analysis > Tools > JSON To Features
```

7. Convert:

```text
data/rj_weekly_metrics.geojson
```

into:

```text
rj_weekly_metrics
```

8. Enable time on `rj_weekly_metrics` using:

```text
week_date
```

9. Style it with `Graduated Colors`.
10. Open:

```text
View > Catalog Pane
```

11. Make a toolbox called:

```text
Dengue_Tools
```

12. Add `range_summary_for_arcgis.py` as a script tool.
13. Add the seven parameters in the correct order.
14. Run it to create:

```text
rj_range_summary
```

15. Style `rj_range_summary` by:

```text
annual_cases_100k
```

or:

```text
log_cases_100k
```

## Quick Field Guide

| What I want to show | Layer | Field |
| --- | --- | --- |
| Weekly raw cases | `rj_weekly_metrics` | `cases` |
| Weekly cases adjusted for population | `rj_weekly_metrics` | `cases_per_100k` |
| Weekly cases adjusted for population with better color spread | `rj_weekly_metrics` | `log_cases_per_100k` |
| Total cases over a range | `rj_range_summary` | `sum_cases` |
| Average cases per year over a range | `rj_range_summary` | `annual_avg_cases` |
| Total range cases per 100k | `rj_range_summary` | `cases_per_100k` |
| Average annual cases per 100k | `rj_range_summary` | `annual_cases_100k` |
| Range cases per 100k with better color spread | `rj_range_summary` | `log_cases_100k` |
| Temperature | either | `temperature` or `avg_temperature` |
| Humidity | either | `humidity` or `avg_humidity` |
| Rainfall | either | `rainfall`, `avg_rainfall`, or `sum_rainfall` |
| Socioeconomic context | either | `idhm` or `avg_idhm` |
