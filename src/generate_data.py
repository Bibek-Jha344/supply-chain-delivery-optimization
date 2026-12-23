from pathlib import Path

import numpy as np
import pandas as pd


SEED = 42
N_RECORDS = 25_000


def generate_delivery_data() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)

    hubs = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai"]
    hub_weights = [0.23, 0.22, 0.21, 0.17, 0.17]
    carriers = ["DHL", "BlueDart", "Delhivery", "EcomExpress", "XpressBees"]
    weather = ["Clear", "Rain", "Heavy Traffic", "Fog"]

    hub_city = rng.choice(hubs, size=N_RECORDS, p=hub_weights)
    carrier = rng.choice(carriers, size=N_RECORDS)
    weather_condition = rng.choice(weather, size=N_RECORDS, p=[0.52, 0.22, 0.18, 0.08])
    distance_km = np.clip(rng.normal(18, 10, N_RECORDS), 2, 95)
    dispatch_hour = rng.integers(0, 24, N_RECORDS)
    promised_mins = np.clip(distance_km * rng.uniform(2.0, 3.2, N_RECORDS) + rng.normal(16, 4, N_RECORDS), 25, 320)
    order_value = np.clip(rng.lognormal(mean=7.2, sigma=0.55, size=N_RECORDS), 300, 25_000)

    base_actual = distance_km * rng.uniform(2.1, 3.35, N_RECORDS) + rng.normal(12, 8, N_RECORDS)
    weather_penalty = pd.Series(weather_condition).map({
        "Clear": 0,
        "Rain": 18,
        "Heavy Traffic": 32,
        "Fog": 24,
    }).to_numpy()
    hub_penalty = pd.Series(hub_city).map({
        "Bengaluru": 12,
        "Mumbai": 16,
        "Delhi": 14,
        "Hyderabad": 8,
        "Chennai": 10,
    }).to_numpy()
    hour = dispatch_hour
    rush_penalty = np.where((hour >= 8) & (hour <= 11), 14, np.where((hour >= 17) & (hour <= 21), 24, 2))
    carrier_effect = pd.Series(carrier).map({
        "DHL": -5,
        "BlueDart": -2,
        "Delhivery": 7,
        "EcomExpress": 12,
        "XpressBees": 9,
    }).to_numpy()
    actual_mins = base_actual + weather_penalty + hub_penalty + rush_penalty + carrier_effect
    actual_mins = np.clip(actual_mins, 8, 420)

    data = pd.DataFrame({
        "delivery_id": [f"DLV-{i:06d}" for i in range(1, N_RECORDS + 1)],
        "hub_city": hub_city,
        "carrier": carrier,
        "weather_condition": weather_condition,
        "distance_km": np.round(distance_km, 1),
        "promised_mins": np.round(promised_mins, 1),
        "actual_mins": np.round(actual_mins, 1),
        "dispatch_hour": dispatch_hour,
        "order_value": np.round(order_value, 2),
    })

    # Realistic null data
    for column, rate in {"weather_condition": 0.018, "distance_km": 0.012, "actual_mins": 0.014,
                         "promised_mins": 0.008, "order_value": 0.006, "carrier": 0.004}.items():
        data.loc[data.sample(frac=rate, random_state=SEED).index, column] = np.nan

    # Inconsistent casing, deliberately preserved in the raw source
    casing_mask = data.sample(frac=0.035, random_state=SEED + 1).index
    data.loc[casing_mask, "hub_city"] = data.loc[casing_mask, "hub_city"].str.lower()
    casing_mask = data.sample(frac=0.025, random_state=SEED + 2).index
    data.loc[casing_mask, "carrier"] = data.loc[casing_mask, "carrier"].str.upper()

    # Negative and extreme delivery-time anomalies
    negative_idx = data.sample(frac=0.006, random_state=SEED + 3).index
    data.loc[negative_idx, "actual_mins"] = rng.choice([-35, -12, -4], size=len(negative_idx))
    outlier_idx = data.sample(frac=0.008, random_state=SEED + 4).index
    data.loc[outlier_idx, "actual_mins"] = rng.integers(700, 1300, size=len(outlier_idx))

    return data


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    output_path = data_dir / "raw_deliveries.csv"
    generate_delivery_data().to_csv(output_path, index=False)
    print(f"Generated {N_RECORDS:,} records at {output_path}")


if __name__ == "__main__":
    main()
