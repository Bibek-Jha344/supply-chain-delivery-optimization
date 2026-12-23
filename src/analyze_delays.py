from pathlib import Path
import json

import numpy as np
import pandas as pd


SEED = 42


def standardize_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.title()


def time_bucket(hour: float) -> str:
    if pd.isna(hour):
        return "Unknown"
    hour = int(hour)
    if 5 <= hour < 12:
        return "Morning"
    if 12 <= hour < 17:
        return "Peak Afternoon"
    if 17 <= hour < 22:
        return "Evening Rush"
    return "Night"


def clean_deliveries(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()

    for column in ["hub_city", "carrier", "weather_condition"]:
        df[column] = standardize_text(df[column])

    numeric_columns = ["distance_km", "promised_mins", "actual_mins", "dispatch_hour", "order_value"]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["distance_km"] = df["distance_km"].fillna(df["distance_km"].median())
    df["promised_mins"] = df["promised_mins"].fillna(df["promised_mins"].median())
    df["actual_mins"] = df["actual_mins"].fillna(df["actual_mins"].median())
    df["dispatch_hour"] = df["dispatch_hour"].fillna(df["dispatch_hour"].median()).clip(0, 23).round().astype(int)
    df["order_value"] = df["order_value"].fillna(df["order_value"].median())
    df["hub_city"] = df["hub_city"].fillna("Unknown")
    df["carrier"] = df["carrier"].fillna("Unknown")
    df["weather_condition"] = df["weather_condition"].fillna("Unknown")

    df["distance_km"] = df["distance_km"].clip(lower=2, upper=95)
    df["promised_mins"] = df["promised_mins"].clip(lower=25, upper=320)
    df["actual_mins"] = df["actual_mins"].clip(lower=25, upper=420)
    df["order_value"] = df["order_value"].clip(lower=300, upper=25_000)

    df["delay_mins"] = df["actual_mins"] - df["promised_mins"]
    df["is_late"] = df["delay_mins"] > 0
    df["time_of_day_bucket"] = df["dispatch_hour"].apply(time_bucket)

    # At-risk SLA cost: 2% of order value per hour of delay, capped at 15% of order value.
    df["sla_breach_cost"] = np.where(
        df["is_late"],
        np.minimum(df["order_value"] * 0.02 * (df["delay_mins"] / 60), df["order_value"] * 0.15),
        0,
    ).round(2)
    return df


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(data_dir / "raw_deliveries.csv")
    df = clean_deliveries(raw)
    cleaned_path = data_dir / "clean_deliveries.csv"
    df.to_csv(cleaned_path, index=False)

    hub_performance = df.groupby("hub_city", dropna=False).agg(
        deliveries=("delivery_id", "count"),
        late_deliveries=("is_late", "sum"),
        late_rate=("is_late", "mean"),
        avg_delay_mins=("delay_mins", "mean"),
        avg_sla_breach_cost=("sla_breach_cost", "mean"),
        total_sla_breach_cost=("sla_breach_cost", "sum"),
    ).reset_index()
    carrier_scorecard = df.groupby("carrier", dropna=False).agg(
        deliveries=("delivery_id", "count"),
        on_time_rate=("is_late", lambda s: 1 - s.mean()),
        late_rate=("is_late", "mean"),
        avg_delay_mins=("delay_mins", "mean"),
        total_sla_breach_cost=("sla_breach_cost", "sum"),
    ).reset_index()
    peak_hour = df.groupby(["time_of_day_bucket", "dispatch_hour"], dropna=False).agg(
        deliveries=("delivery_id", "count"),
        late_rate=("is_late", "mean"),
        avg_delay_mins=("delay_mins", "mean"),
        total_sla_breach_cost=("sla_breach_cost", "sum"),
    ).reset_index().sort_values("dispatch_hour")
    weather_hub = df.groupby(["hub_city", "weather_condition"], dropna=False).agg(
        deliveries=("delivery_id", "count"),
        late_rate=("is_late", "mean"),
        avg_delay_mins=("delay_mins", "mean"),
    ).reset_index()

    numeric = df[["distance_km", "promised_mins", "actual_mins", "dispatch_hour", "order_value", "delay_mins", "sla_breach_cost"]]
    correlation = numeric.corr(numeric_only=True)["delay_mins"].sort_values(ascending=False)

    summary = {
        "total_deliveries": int(len(df)),
        "late_deliveries": int(df["is_late"].sum()),
        "late_delivery_rate": float(df["is_late"].mean()),
        "average_delay_mins": float(df["delay_mins"].mean()),
        "total_sla_breach_cost": float(df["sla_breach_cost"].sum()),
        "hub_performance": hub_performance.to_dict(orient="records"),
        "carrier_scorecard": carrier_scorecard.to_dict(orient="records"),
        "peak_hour_bottlenecks": peak_hour.to_dict(orient="records"),
        "weather_hub": weather_hub.to_dict(orient="records"),
        "delay_correlations": correlation.to_dict(),
    }

    output_path = data_dir / "analysis_summary.json"
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    print(f"Cleaned {len(df):,} records to {cleaned_path}")
    print(f"Late delivery rate: {df['is_late'].mean():.2%}")


if __name__ == "__main__":
    main()
