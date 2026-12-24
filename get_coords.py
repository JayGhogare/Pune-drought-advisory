import pandas as pd
import re
from geopy.geocoders import Nominatim
import time

df = pd.read_csv("lgd_pune.csv")
df.columns = df.columns.str.strip()

# Extract Taluka (Sub-District) from 'Hierarchy' column
def extract_taluka(h):
    m = re.search(r'([A-Za-z\s\-]+)\(Sub-District\)', str(h), re.IGNORECASE)
    if m:
        return m.group(1).strip().upper()
    parts = [p.strip() for p in str(h).split('/')]
    return re.sub(r'\(.*?\)', '', parts[-1]).strip().upper() if parts else ""

df["SUB_DIST"] = df["Hierarchy"].apply(extract_taluka)
df["village_en"] = df["Village Name (In English)"].astype(str).str.strip()
df["village_mr"] = df["Village Name (In Local language)"].astype(str).str.strip()

# Keep only clean needed columns
df = df[["SUB_DIST", "Village LGD Code", "village_en", "village_mr"]].copy()
print("Sample extracted rows:")
print(df.head(3))
print(f"\nStarting geocoding for {len(df)} villages...")

geolocator = Nominatim(user_agent="pune_drought_portal_v1")
lats, lons = [], []

for idx, (_, row) in enumerate(df.iterrows(), start=1):
    query = f"{row['village_en']}, {row['SUB_DIST']}, Pune, Maharashtra, India"
    try:
        loc = geolocator.geocode(query, timeout=10)
        lats.append(loc.latitude if loc else None)
        lons.append(loc.longitude if loc else None)
    except Exception:
        lats.append(None)
        lons.append(None)

    if idx % 25 == 0 or idx == len(df):
        found = sum(x is not None for x in lats)
        print(f"Processed {idx}/{len(df)} | Found coords: {found}")

    # Save checkpoint every 100 rows
    if idx % 100 == 0:
        temp = df.iloc[:idx].copy()
        temp["lat"] = lats
        temp["lon"] = lons
        temp.dropna(subset=["lat", "lon"]).to_csv("pune_villages_coords.csv", index=False)

    time.sleep(1)

df["lat"] = lats
df["lon"] = lons
clean_df = df.dropna(subset=["lat", "lon"])
clean_df.to_csv("pune_villages_coords.csv", index=False)
print(f"\nDone! Saved {len(clean_df)} villages to pune_villages_coords.csv")
