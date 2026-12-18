#!/usr/bin/env python3
"""Rebuild the Rental Business Analytics case-study charts from source CSVs.

The charts are calculated from the published synthetic dataset and use the
same typography, plot-area and grid conventions as the Streamlit app, with a softer muted-red accent for portfolio readability.

Example:
  python _maintenance/chart-sources/rental-business-analytics/generate_case_study_charts.py \
      --data-dir ../rental-business-analytics/Data \
      --output-dir assets/images
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

# Exact palette from Dashboard_Automation_Workflow/src/theme.py
COLORS = {
    "background": "#F2F2F2",
    "surface": "#FFFFFF",
    "text": "#252525",
    "muted": "#686868",
    "border": "#DADADA",
    "blue": "#4779A8",
    "red": "#A86B6B",
    "green": "#3F806B",
    "grid": "#EAEAEA",
}

MONTH_ORDER = list(range(1, 12))
TENURE_BINS = [-1, 30, 90, 180, float("inf")]
TENURE_LABELS = ["0–30 days", "31–90 days", "91–180 days", "180+ days"]
LAG_BINS = [0, 7, 30, 60, 90, float("inf")]
LAG_LABELS = ["1–7 days", "8–30 days", "31–60 days", "61–90 days", "90+ days"]


def style_axes(ax, *, grid_axis: str = "y") -> None:
    ax.set_facecolor(COLORS["surface"])
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color=COLORS["grid"], linewidth=1.0)
    ax.grid(axis="x" if grid_axis == "y" else "y", visible=False)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(COLORS["border"])
    ax.tick_params(axis="both", colors=COLORS["muted"], length=0, labelsize=15)
    ax.xaxis.label.set_color(COLORS["muted"])
    ax.yaxis.label.set_color(COLORS["muted"])


def new_figure():
    # 1600 x 720 px, matching the wide dashboard panel proportions.
    fig, ax = plt.subplots(figsize=(16, 7.2), dpi=100)
    fig.patch.set_facecolor(COLORS["surface"])
    ax.set_facecolor(COLORS["surface"])
    return fig, ax


def load_sources(data_dir: Path):
    customers = pd.read_csv(data_dir / "customers.txt", parse_dates=["signup_date"])
    rentals = pd.read_csv(data_dir / "rentals.txt", parse_dates=["start_date", "end_date"])
    payments = pd.read_csv(data_dir / "payments.txt", parse_dates=["payment_date"])
    required = {"customers": 500, "rentals": 660, "payments": 2155}
    actual = {"customers": len(customers), "rentals": len(rentals), "payments": len(payments)}
    if actual != required:
        raise ValueError(f"Unexpected source row counts: {actual}; expected {required}")
    return customers, rentals, payments


def monthly_collections(payments: pd.DataFrame) -> pd.Series:
    successful = payments.loc[payments["status"].eq("success")].copy()
    successful["month"] = successful["payment_date"].dt.month
    monthly = successful.groupby("month")["amount"].sum().reindex(MONTH_ORDER, fill_value=0)
    june, october = int(monthly.loc[6]), int(monthly.loc[10])
    if june != 275840 or october != 182129:
        raise AssertionError(f"Collection validation failed: June={june}, October={october}")
    return monthly


def tenure_failure(customers: pd.DataFrame, rentals: pd.DataFrame, payments: pd.DataFrame) -> pd.DataFrame:
    payment_analysis = (
        payments.merge(rentals[["rental_id", "customer_id"]], on="rental_id", how="left", validate="many_to_one")
        .merge(customers[["customer_id", "signup_date"]], on="customer_id", how="left", validate="many_to_one")
    )
    payment_analysis["tenure_days"] = (payment_analysis["payment_date"] - payment_analysis["signup_date"]).dt.days
    payment_analysis["tenure_band"] = pd.cut(
        payment_analysis["tenure_days"], bins=TENURE_BINS, labels=TENURE_LABELS
    )
    failed = payment_analysis.loc[payment_analysis["status"].eq("failed")].copy()
    failed_summary = failed.groupby("tenure_band", observed=True).agg(
        failed_transactions=("payment_id", "count"),
        failed_value=("amount", "sum"),
    )
    total_summary = payment_analysis.groupby("tenure_band", observed=True).agg(
        total_attempts=("payment_id", "count")
    )
    result = failed_summary.join(total_summary)
    result["value_share_pct"] = result["failed_value"] / failed["amount"].sum() * 100
    result["failure_rate_pct"] = result["failed_transactions"] / result["total_attempts"] * 100
    result = result.reindex(TENURE_LABELS).dropna(subset=["failed_value"])
    if int(result["failed_transactions"].sum()) != 228 or int(result["failed_value"].sum()) != 223172:
        raise AssertionError("Failed-payment totals do not match the validated notebook findings")
    return result


def post_end_payments(rentals: pd.DataFrame, payments: pd.DataFrame) -> pd.DataFrame:
    merged = payments.merge(
        rentals[["rental_id", "end_date"]], on="rental_id", how="left", validate="many_to_one"
    )
    merged = merged.loc[merged["end_date"].notna()].copy()
    merged["days_after_end"] = (merged["payment_date"] - merged["end_date"]).dt.days
    post_end = merged.loc[merged["days_after_end"].gt(0)].copy()
    post_end["lag_band"] = pd.cut(
        post_end["days_after_end"], bins=LAG_BINS, labels=LAG_LABELS
    )
    result = (
        post_end.groupby(["lag_band", "status"], observed=False)["payment_id"]
        .count().unstack(fill_value=0).reindex(LAG_LABELS).fillna(0)
    )
    for status in ("success", "failed"):
        if status not in result.columns:
            result[status] = 0
    result = result[["success", "failed"]].astype(int)
    if int(result.to_numpy().sum()) != 332 or post_end["rental_id"].nunique() != 168:
        raise AssertionError("Post-end payment totals do not match the validated notebook findings")
    if int(post_end.loc[post_end["status"].eq("success"), "amount"].sum()) != 297807:
        raise AssertionError("Successful post-end payment value does not match validated finding")
    return result


def chart_monthly(monthly: pd.Series, output: Path) -> None:
    fig, ax = new_figure()
    months = ["Jan*", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov*"]
    vals = monthly.to_numpy(dtype=float)
    colors = [COLORS["blue"]] * len(vals)
    colors[9] = COLORS["red"]    # October comparison endpoint
    x = np.arange(len(vals))
    bars = ax.bar(x, vals, width=0.62, color=colors, edgecolor="none", zorder=3)
    ax.set_xticks(x, months)
    ax.set_ylabel("Successful collections (₹)", fontsize=16, labelpad=14)
    ax.set_xlabel("Payment month", fontsize=16, labelpad=14)
    ax.set_ylim(0, 330000)
    ax.yaxis.set_major_locator(MultipleLocator(50000))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k" if v else "₹0"))
    style_axes(ax, grid_axis="y")
    ax.tick_params(axis="x", pad=11)
    for idx, (bar, value) in enumerate(zip(bars, vals)):
        ax.text(bar.get_x() + bar.get_width()/2, value + 6500, f"₹{value/1000:.0f}k", ha="center", va="bottom", fontsize=14, color=COLORS["text"])
    fig.subplots_adjust(left=0.085, right=0.985, top=0.96, bottom=0.19)
    fig.savefig(output, facecolor=COLORS["surface"], dpi=100)
    plt.close(fig)


def chart_tenure(tenure: pd.DataFrame, output: Path) -> None:
    fig, ax = new_figure()
    labels = tenure.index.astype(str).tolist()
    values = tenure["failed_value"].to_numpy(dtype=float)
    shares = tenure["value_share_pct"].to_numpy(dtype=float)
    rates = tenure["failure_rate_pct"].to_numpy(dtype=float)
    y = np.arange(len(labels))
    # Failed-payment values use the muted red accent derived from the dashboard palette for portfolio readability.
    colors = [COLORS["red"] for _ in labels]
    bars = ax.barh(y, values, height=0.52, color=colors, edgecolor="none", zorder=3)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 255000)
    ax.set_xlabel("Gross failed-payment value (₹)", fontsize=16, labelpad=14)
    ax.xaxis.set_major_locator(MultipleLocator(50000))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k" if v else "₹0"))
    style_axes(ax, grid_axis="x")
    ax.tick_params(axis="y", pad=12)
    for bar, value, share, rate in zip(bars, values, shares, rates):
        ax.text(bar.get_width() + 3500, bar.get_y() + bar.get_height()/2,
                f"₹{value:,.0f}  ·  {share:.1f}% share  ·  {rate:.1f}% failure",
                va="center", ha="left", fontsize=14, color=COLORS["text"])
    fig.subplots_adjust(left=0.155, right=0.985, top=0.95, bottom=0.18)
    fig.savefig(output, facecolor=COLORS["surface"], dpi=100)
    plt.close(fig)


def chart_post_end(post_end: pd.DataFrame, output: Path) -> None:
    fig, ax = new_figure()
    labels = post_end.index.astype(str).tolist()
    success = post_end["success"].to_numpy(dtype=float)
    failed = post_end["failed"].to_numpy(dtype=float)
    y = np.arange(len(labels))
    ax.barh(y, success, height=0.52, color=COLORS["green"], edgecolor="none", label="Successful", zorder=3)
    ax.barh(y, failed, left=success, height=0.52, color=COLORS["red"], edgecolor="none", label="Failed", zorder=3)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 190)
    ax.set_xlabel("Payment records after recorded rental end date", fontsize=16, labelpad=14)
    ax.xaxis.set_major_locator(MultipleLocator(25))
    style_axes(ax, grid_axis="x")
    ax.tick_params(axis="y", pad=12)
    for idx, (s, f) in enumerate(zip(success, failed)):
        total = int(s + f)
        ax.text(total + 2.5, idx, f"{total}", va="center", ha="left", fontsize=14, color=COLORS["text"])
        # Segment counts are shown inside the stack where there is enough room.
        if s >= 35:
            ax.text(s/2, idx, f"{int(s)}", va="center", ha="center", fontsize=13, color=COLORS["surface"], fontweight="bold")
        if f >= 9:
            ax.text(s + f/2, idx, f"{int(f)}", va="center", ha="center", fontsize=12, color=COLORS["surface"], fontweight="bold")
    legend = ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), frameon=False, ncol=2, fontsize=13)
    for text in legend.get_texts():
        text.set_color(COLORS["text"])
    fig.subplots_adjust(left=0.155, right=0.985, top=0.84, bottom=0.18)
    fig.savefig(output, facecolor=COLORS["surface"], dpi=100)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True, help="Directory containing customers.txt, rentals.txt and payments.txt")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory to receive the three PNG charts")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    customers, rentals, payments = load_sources(args.data_dir)
    monthly = monthly_collections(payments)
    tenure = tenure_failure(customers, rentals, payments)
    post_end = post_end_payments(rentals, payments)

    chart_monthly(monthly, args.output_dir / "rental-monthly-successful-collections.png")
    chart_tenure(tenure, args.output_dir / "rental-failed-payment-by-tenure.png")
    chart_post_end(post_end, args.output_dir / "rental-post-end-payment-exceptions.png")

    print("Generated three case-study charts from the source synthetic CSV files.")
    print(f"Monthly June→October change: {monthly.loc[10]/monthly.loc[6]-1:.1%}")
    print(f"Failed-payment records: {int(tenure.failed_transactions.sum())}; gross value: ₹{int(tenure.failed_value.sum()):,}")
    print(f"Post-end payment records: {int(post_end.to_numpy().sum())}; affected rentals: 168")
    print("Chart theme: dashboard-inspired palette (#4779A8 blue, #3F806B green, #A86B6B muted red), white plot area, dashboard grid.")

if __name__ == "__main__":
    main()
