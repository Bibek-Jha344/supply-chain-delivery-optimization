from pathlib import Path
import json

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")
COLORS = ["#2F5597", "#ED7D31", "#70AD47", "#A5A5A5"]


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"
    chart_dir = project_root / "outputs" / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_dir / "clean_deliveries.csv")

    city_weather = df.groupby(["hub_city", "weather_condition"], observed=True)["is_late"].mean().mul(100).reset_index()
    pivot = city_weather.pivot(index="hub_city", columns="weather_condition", values="is_late")
    ax = pivot.plot(kind="bar", figsize=(11, 6), width=0.78, color=COLORS)
    ax.set_title("Late Delivery Rate by City and Weather", fontsize=15, weight="bold")
    ax.set_xlabel("Metro Hub")
    ax.set_ylabel("Late Delivery Rate (%)")
    ax.legend(title="Weather", bbox_to_anchor=(1.01, 1), loc="upper left")
    ax.tick_params(axis="x", rotation=25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "late_delivery_rate_city_weather.png", dpi=180)
    plt.close()

    hour_delay = df.groupby("dispatch_hour", observed=True)["delay_mins"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.lineplot(data=hour_delay, x="dispatch_hour", y="delay_mins", marker="o", linewidth=2.5, color="#4472C4", ax=ax)
    ax.set_title("Average Delay by Dispatch Hour", fontsize=15, weight="bold")
    ax.set_xlabel("Dispatch Hour")
    ax.set_ylabel("Average Delay (minutes)")
    ax.set_xticks(range(0, 24))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "average_delay_dispatch_hour.png", dpi=180)
    plt.close()

    carrier = df.groupby("carrier", observed=True)["is_late"].agg(on_time=lambda s: (1-s.mean())*100).sort_values("on_time")
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(carrier.index, carrier["on_time"], color="#5B9BD5")
    ax.set_title("Carrier On-Time Performance", fontsize=15, weight="bold")
    ax.set_xlabel("On-Time Delivery Rate (%)")
    ax.set_ylabel("Carrier")
    ax.set_xlim(0, 100)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, value in zip(bars, carrier["on_time"]):
        ax.text(value + 0.8, bar.get_y() + bar.get_height()/2, f"{value:.1f}%", va="center")
    plt.tight_layout()
    plt.savefig(chart_dir / "carrier_on_time_performance.png", dpi=180)
    plt.close()

    print(f"Saved 3 charts to {chart_dir}")


if __name__ == "__main__":
    main()
