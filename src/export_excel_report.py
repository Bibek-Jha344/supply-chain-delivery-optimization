from pathlib import Path
import json

import pandas as pd
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def format_sheet(writer, sheet_name: str, df: pd.DataFrame, currency_columns=None, percent_columns=None) -> None:
    workbook = writer.book
    worksheet = workbook[sheet_name]
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(horizontal="center")

    for idx, column in enumerate(df.columns, start=1):
        width = min(max(len(str(column)) + 2, 12), 28)
        worksheet.column_dimensions[get_column_letter(idx)].width = width
        if df[column].dtype.kind in "fc":
            for row in worksheet.iter_cols(min_col=idx, max_col=idx, min_row=2, max_row=worksheet.max_row):
                for cell in row:
                    cell.alignment = Alignment(horizontal="right")

    currency_columns = currency_columns or []
    percent_columns = percent_columns or []
    for column_name in currency_columns:
        if column_name in df.columns:
            col = df.columns.get_loc(column_name) + 1
            for cell in worksheet.iter_cols(min_col=col, max_col=col, min_row=2, max_row=worksheet.max_row):
                for item in cell:
                    item.number_format = '₹#,##0.00'
    for column_name in percent_columns:
        if column_name in df.columns:
            col = df.columns.get_loc(column_name) + 1
            for cell in worksheet.iter_cols(min_col=col, max_col=col, min_row=2, max_row=worksheet.max_row):
                for item in cell:
                    item.number_format = "0.0%"

    for col_idx in range(1, worksheet.max_column + 1):
        if df.iloc[:, col_idx - 1].dtype.kind in "fc":
            letter = get_column_letter(col_idx)
            worksheet.conditional_formatting.add(
                f"{letter}2:{letter}{worksheet.max_row}",
                ColorScaleRule(start_type="min", start_color="63BE7B",
                               mid_type="percentile", mid_value=50, mid_color="FFEB84",
                               end_type="max", end_color="F8696B"),
            )


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"
    outputs_dir = project_root / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_dir / "clean_deliveries.csv")
    with (data_dir / "analysis_summary.json").open("r", encoding="utf-8") as handle:
        summary = json.load(handle)

    kpis = pd.DataFrame([{
        "Total Deliveries": summary["total_deliveries"],
        "Late Deliveries": summary["late_deliveries"],
        "Late Delivery Rate": summary["late_delivery_rate"],
        "Average Delay (mins)": summary["average_delay_mins"],
        "Total SLA Breach Cost": summary["total_sla_breach_cost"],
    }])
    hub = pd.DataFrame(summary["hub_performance"]).sort_values("late_rate", ascending=False)
    carrier = pd.DataFrame(summary["carrier_scorecard"]).sort_values("on_time_rate", ascending=False)
    peak = pd.DataFrame(summary["peak_hour_bottlenecks"]).sort_values("late_rate", ascending=False)

    hub.columns = [column.replace("_", " ").title() for column in hub.columns]
    carrier.columns = [column.replace("_", " ").title() for column in carrier.columns]
    peak.columns = [column.replace("_", " ").title() for column in peak.columns]

    output_path = outputs_dir / "Supply_Chain_Executive_Report.xlsx"
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        kpis.to_excel(writer, sheet_name="Executive_KPIs", index=False)
        hub.to_excel(writer, sheet_name="Hub_Performance", index=False)
        carrier.to_excel(writer, sheet_name="Carrier_Scorecard", index=False)
        peak.to_excel(writer, sheet_name="Peak_Hour_Bottlenecks", index=False)

        format_sheet(writer, "Executive_KPIs", kpis,
                     currency_columns=["Total SLA Breach Cost"], percent_columns=["Late Delivery Rate"])
        format_sheet(writer, "Hub_Performance", hub,
                     currency_columns=["Avg Sla Breach Cost", "Total Sla Breach Cost"],
                     percent_columns=["Late Rate"])
        format_sheet(writer, "Carrier_Scorecard", carrier,
                     currency_columns=["Total Sla Breach Cost"],
                     percent_columns=["On Time Rate", "Late Rate"])
        format_sheet(writer, "Peak_Hour_Bottlenecks", peak,
                     currency_columns=["Total Sla Breach Cost"], percent_columns=["Late Rate"])

    print(f"Excel report created at {output_path}")


if __name__ == "__main__":
    main()
