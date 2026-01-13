import pandas as pd

df = pd.read_parquet("green_tripdata_2025-11.parquet")
zones = pd.read_csv("taxi_zone_lookup.csv")

# Convert pickup datetime to datetime
df['lpep_pickup_datetime'] = pd.to_datetime(df['lpep_pickup_datetime'])

# Metric 1: Number of short trips (<=1 mile)
short_trips_count = df[
    (df['lpep_pickup_datetime'] >= '2025-11-01') &
    (df['lpep_pickup_datetime'] < '2025-12-01') &
    (df['trip_distance'] <= 1)
].shape[0]

# Metric 2: Pickup day with longest trip (<100 miles)
df_filtered = df[df['trip_distance'] < 100]
max_trip_row = df_filtered.loc[df_filtered['trip_distance'].idxmax()]
longest_trip_day = max_trip_row['lpep_pickup_datetime'].date()
longest_trip_distance = max_trip_row['trip_distance']

# Metric 3: Pickup zone with largest total_amount on Nov 18
nov18_trips = df[df['lpep_pickup_datetime'].dt.date == pd.to_datetime('2025-11-18').date()]
zone_totals = nov18_trips.groupby('PULocationID')['total_amount'].sum().reset_index()
max_zone_id = zone_totals.loc[zone_totals['total_amount'].idxmax(), 'PULocationID']
max_zone_total = zone_totals['total_amount'].max()
max_zone_name = zones.loc[zones['LocationID'] == max_zone_id, 'Borough'].values[0] + " - " + \
                zones.loc[zones['LocationID'] == max_zone_id, 'Zone'].values[0]

# Dropoff zone with largest tip for pickups in "East Harlem North"
pickup_zone_id = zones.loc[zones['Zone'] == "East Harlem North", 'LocationID'].values[0]
nov_pickups = df[
    (df['lpep_pickup_datetime'] >= '2025-11-01') &
    (df['lpep_pickup_datetime'] < '2025-12-01') &
    (df['PULocationID'] == pickup_zone_id)
]

dropoff_tips = nov_pickups.groupby('DOLocationID')['tip_amount'].sum().reset_index()
max_dropoff_id = dropoff_tips.loc[dropoff_tips['tip_amount'].idxmax(), 'DOLocationID']
max_dropoff_tip = dropoff_tips['tip_amount'].max()
dropoff_zone_name = zones.loc[zones['LocationID'] == max_dropoff_id, 'Borough'].values[0] + " - " + \
                    zones.loc[zones['LocationID'] == max_dropoff_id, 'Zone'].values[0]

#Summary
summary = pd.DataFrame({
    "Metric": [
        "Short trips (<=1 mile) in Nov 2025",
        "Pickup day with longest trip (<100 miles)",
        "Pickup zone with largest total_amount on Nov 18",
        "Dropoff zone with largest total tip for East Harlem North pickups"
    ],
    "Result": [
        short_trips_count,
        f"{longest_trip_day} ({longest_trip_distance} miles)",
        f"{max_zone_name} (${max_zone_total:.2f})",
        f"{dropoff_zone_name} (${max_dropoff_tip:.2f})"
    ]
})

print(summary)
