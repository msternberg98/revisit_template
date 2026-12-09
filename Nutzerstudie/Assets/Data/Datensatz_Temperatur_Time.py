import xarray as xr
import pandas as pd
import numpy as np
from pathlib import Path

# Eingabe
folder = Path ("E:/Bachelorarbeit/Daten/Temperatur/rcp85_Temperatur_raw_data")
files = sorted (folder.glob ("*.nc"))

print (f"{len (files)} Dateien gefunden")

# Ausgabeordner
output_folder = Path ("E:/Bachelorarbeit/Daten/Temperatur/Verarbeitete_Temperaturdaten/Celsius")
output_folder.mkdir (exist_ok = True)

# Ensemble laden
ds = xr.open_mfdataset (files,
    combine = "nested",
    concat_dim = "ensemble",
    engine = "netcdf4")

# Temperaturvariable
temp = ds ["ts"]

# Kelvin -> Celsius
temp = temp - 273.15

# Kennzahlen für jeden Zeitpunkt berechnen
results = []
n_times = len (ds.time)

print (f"{n_times} Zeitpunkte gefunden")

for t in range (n_times):

    print (f"Zeitpunkt {t+1}/{n_times}", end="\r")

    temp_t = temp.isel (time = t)
    mean_t = temp_t.mean (dim = "ensemble")
    std_t = temp_t.std (dim = "ensemble")

    mean_range = float (mean_t.max ().compute () - mean_t.min ().compute ())
    std_range = float (std_t.max ().compute () - std_t.min ().compute ())

    results.append ({
        "time_index": t,
        "date": str (pd.to_datetime (ds.time.values [t])),
        "mean_range": mean_range,
        "std_range": std_range})

print ("\nKennzahlen berechnet.")

# Übersicht speichern
df_ranges = pd.DataFrame (results)
df_ranges.to_excel (output_folder / "temperature_timepoint_analysis.xlsx", index = False)
df_ranges.to_csv (output_folder / "temperature_timepoint_analysis.csv", index = False)

# Zeitpunkte auswählen
used_times = set ()
selected_times = {}

# Größte Mean-Spanne
sorted_max_mean = (df_ranges.sort_values ("mean_range", ascending = False))

for _, row in sorted_max_mean.iterrows ():

    t = int (row ["time_index"])

    if t not in used_times:

        selected_times ["max_mean_range"] = t
        used_times.add (t)
        break

# Kleinste Mean-Spanne
sorted_min_mean = (df_ranges.sort_values ("mean_range", ascending = True))

for _, row in sorted_min_mean.iterrows ():

    t = int (row ["time_index"])

    if t not in used_times:

        selected_times["min_mean_range"] = t
        used_times.add (t)
        break

# Größte Std-Spanne
sorted_max_std = (df_ranges.sort_values ("std_range", ascending = False))

for _, row in sorted_max_std.iterrows ():

    t = int (row ["time_index"])

    if t not in used_times:

        selected_times ["max_std_range"] = t
        used_times.add (t)
        break

# Kleinste Std-Spanne
sorted_min_std = (df_ranges.sort_values ("std_range", ascending = True))

for _, row in sorted_min_std.iterrows ():

    t = int (row ["time_index"])

    if t not in used_times:

        selected_times ["min_std_range"] = t
        used_times.add (t)
        break

# Gewählte Zeitpunkte ausgeben
print ("\nAusgewählte Zeitpunkte:")

for name, t in selected_times.items ():

    date = pd.to_datetime (ds.time.values [t])

    print (f"{name}: "
        f"Index = {t}, "
        f"Datum = {date}")

# Datensätze exportieren
for dataset_name, t in selected_times.items ():

    print (f"\nExportiere {dataset_name}")

    temp_t = temp.isel (time = t)
    mean_t = temp_t.mean (dim = "ensemble").compute ()
    std_t = temp_t.std (dim = "ensemble").compute ()

    df = pd.DataFrame ({

        "latitude": mean_t ["lat"].values.repeat (len (mean_t ["lon"])),
        "longitude": np.tile (mean_t ["lon"].values, len (mean_t ["lat"])),
        "mean_temperature": mean_t.values.flatten (),
        "uncertainty_std": std_t.values.flatten ()
    })

    df = df.dropna ()

    excel_path = (output_folder / f"temperature_{dataset_name}.xlsx")
    csv_path = (output_folder / f"temperature_{dataset_name}.csv")

    df.to_excel (excel_path, index = False)
    df.to_csv (csv_path, index = False)

print ("\nAlle Datensätze exportiert.")