#Name = Swayam Kumar
#email = swayam.kumar@rungta.org   
#erp = RU-26-02601
#section = B3
#Ps no. = 15

"""Rainfall Data Analyzer - analyze monthly rainfall stored in a CSV file."""

from pathlib import Path
import argparse
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


MONTHS = {
    "jan": "Jan", "january": "Jan",
    "feb": "Feb", "february": "Feb",
    "mar": "Mar", "march": "Mar",
    "apr": "Apr", "april": "Apr",
    "may": "May",
    "jun": "Jun", "june": "Jun",
    "jul": "Jul", "july": "Jul",
    "aug": "Aug", "august": "Aug",
    "sep": "Sep", "sept": "Sep", "september": "Sep",
    "oct": "Oct", "october": "Oct",
    "nov": "Nov", "november": "Nov",
    "dec": "Dec", "december": "Dec",
}
MONTH_ORDER = list(dict.fromkeys(MONTHS.values()))


def load_rainfall(csv_path):
    """Load and validate Month,Rainfall rows. Invalid rows are skipped with reasons."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    # Read as text so malformed rainfall values can be reported and skipped.
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    if len(raw.columns) < 2:
        raise ValueError("CSV must contain at least two columns: Month and Rainfall.")

    # Accept any first two column names, including the sample's Month,Rainfall.
    month_col, rain_col = raw.columns[:2]
    valid_rows = []
    skipped = []

    for csv_row_number, row in enumerate(raw.itertuples(index=False, name=None), start=2):
        month_raw = str(row[0]).strip()
        rain_raw = str(row[1]).strip()

        # Also tolerate a headerless file.
        if csv_row_number == 2 and month_raw.lower() in {"month", "months"}:
            continue

        month_key = month_raw.lower()
        month = MONTHS.get(month_key)
        if month is None:
            skipped.append((csv_row_number, f"invalid month '{month_raw}'"))
            continue

        try:
            rainfall = float(rain_raw)
        except (TypeError, ValueError):
            skipped.append((csv_row_number, f"invalid rainfall '{rain_raw}'"))
            continue

        if not np.isfinite(rainfall):
            skipped.append((csv_row_number, "rainfall must be a finite number"))
            continue
        if rainfall < 0:
            skipped.append((csv_row_number, "rainfall cannot be negative"))
            continue

        valid_rows.append({"Month": month, "Rainfall": rainfall})

    data = pd.DataFrame(valid_rows, columns=["Month", "Rainfall"])
    if not data.empty:
        # If a month appears more than once, retain all readings and aggregate by month.
        data["Month"] = pd.Categorical(data["Month"], categories=MONTH_ORDER, ordered=True)
        data = data.sort_values("Month").reset_index(drop=True)
    return data, skipped


def calculate_statistics(data):
    """Calculate required statistics using NumPy population standard deviation."""
    values = data["Rainfall"].to_numpy(dtype=float)
    if values.size == 0:
        raise ValueError("No valid rainfall records were found.")
    return {
        "total": float(np.sum(values)),
        "mean": float(np.mean(values)),
        "maximum": float(np.max(values)),
        "minimum": float(np.min(values)),
        "std_dev": float(np.std(values)),  # population standard deviation (ddof=0)
        "max_months": data.loc[data["Rainfall"] == np.max(values), "Month"].astype(str).tolist(),
        "min_months": data.loc[data["Rainfall"] == np.min(values), "Month"].astype(str).tolist(),
        "heavy_months": data.loc[data["Rainfall"] > 200, "Month"].astype(str).tolist(),
    }


def monthly_totals(data):
    """Aggregate rainfall for repeated month entries, in calendar order."""
    if data.empty:
        return pd.Series(dtype=float)
    return data.groupby("Month", observed=True)["Rainfall"].sum().dropna()


def print_report(data, skipped):
    stats = calculate_statistics(data)
    print("\n========== RAINFALL STATISTICS ==========")
    print(f"Valid records       : {len(data)}")
    print(f"Total rainfall      : {stats['total']:.2f} mm")
    print(f"Average rainfall    : {stats['mean']:.2f} mm")
    print(f"Maximum rainfall    : {', '.join(stats['max_months'])} ({stats['maximum']:.2f} mm)")
    print(f"Minimum rainfall    : {', '.join(stats['min_months'])} ({stats['minimum']:.2f} mm)")
    print(f"Population std. dev.: {stats['std_dev']:.2f} mm")
    heavy = list(dict.fromkeys(stats["heavy_months"]))
    print("Heavy-rainfall months (>200 mm): " + (", ".join(heavy) if heavy else "None"))

    if skipped:
        print(f"\nSkipped rows ({len(skipped)}):")
        for row_num, reason in skipped:
            print(f"  Row {row_num}: {reason}")
    else:
        print("\nSkipped rows: 0")

    print("\n========== MONTHLY COMPARISON ==========")
    totals = monthly_totals(data)
    for month, value in totals.items():
        label = "Above average" if value > stats["mean"] else "Below average" if value < stats["mean"] else "Equal to average"
        print(f"{str(month):>3}: {value:8.2f} mm  ({label})")
    return stats


def create_plots(data, output_dir="."):
    """Save a monthly rainfall bar chart and a rainfall trend line chart."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    totals = monthly_totals(data)
    if totals.empty:
        raise ValueError("No valid records available to plot.")

    average = float(totals.mean())

    plt.figure(figsize=(9, 5))
    bars = plt.bar(totals.index.astype(str), totals.values)
    plt.axhline(average, linestyle="--", label=f"Average: {average:.2f} mm")
    plt.title("Monthly Rainfall")
    plt.xlabel("Month")
    plt.ylabel("Rainfall (mm)")
    plt.grid(axis="y", alpha=0.25)
    plt.legend()
    for bar, value in zip(bars, totals.values):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{value:g}",
                 ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    bar_path = output / "monthly_rainfall.png"
    plt.savefig(bar_path, dpi=150)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.plot(totals.index.astype(str), totals.values, marker="o")
    plt.axhline(average, linestyle="--", label=f"Average: {average:.2f} mm")
    plt.title("Rainfall Trend")
    plt.xlabel("Month")
    plt.ylabel("Rainfall (mm)")
    plt.grid(alpha=0.25)
    plt.legend()
    plt.tight_layout()
    trend_path = output / "rainfall_trend.png"
    plt.savefig(trend_path, dpi=150)
    plt.close()
    return bar_path, trend_path


def run_menu(csv_path):
    try:
        data, skipped = load_rainfall(csv_path)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        print(f"Error: {exc}")
        return 1

    if data.empty:
        print("No valid rainfall data found. Please check the CSV file.")
        for row_num, reason in skipped:
            print(f"Row {row_num}: {reason}")
        return 1

    while True:
        print("\n===== Rainfall Data Analyzer =====")
        print("1. Display statistics")
        print("2. Compare months and generate charts")
        print("3. Display statistics and generate charts")
        print("4. Exit")
        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            print_report(data, skipped)
        elif choice == "2":
            stats = print_report(data, skipped)
            bar_path, trend_path = create_plots(data)
            print(f"\nCharts saved: {bar_path} and {trend_path}")
        elif choice == "3":
            print_report(data, skipped)
            bar_path, trend_path = create_plots(data)
            print(f"\nCharts saved: {bar_path} and {trend_path}")
        elif choice == "4":
            print("Thank you for using Rainfall Data Analyzer.")
            return 0
        else:
            print("Invalid choice. Please enter a number from 1 to 4.")


def main():
    parser = argparse.ArgumentParser(description="Analyze monthly rainfall from a CSV file.")
    parser.add_argument("csv_file", nargs="?", default="rain.csv",
                        help="CSV path (default: rain.csv)")
    args = parser.parse_args()
    return run_menu(args.csv_file)


if __name__ == "__main__":
    sys.exit(main())
