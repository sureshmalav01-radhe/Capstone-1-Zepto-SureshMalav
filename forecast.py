import pandas as pd

WINDOW = 12      # R2: look-back window in weeks
MIN_WEEKS = 4    # R2: minimum non-festive weeks needed for a baseline
HORIZON = 4      # forecast weeks after the origin


def load_weekly():
    """Load weekly_demand.csv and attach each SKU's category from sku_master.csv."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    master = pd.read_csv("data/sku_master.csv")[["sku_id", "category"]]
    return weekly.merge(master, on="sku_id", how="left")


def load_week_calendar():
    """Return one row per week_no with week_start and festival_label (blank = NaN)."""
    cal = pd.read_csv("data/calendar.csv")
    return cal.drop_duplicates("week_no")[["week_no", "week_start", "festival_label"]]


def baseline_stats(weekly, sku_id, week_no):
    """Return (mean, n) of a SKU's non-festive weekly_units in weeks
    week_no-12 .. week_no-1. Blank weeks are skipped, never counted as 0."""
    rows = weekly[
        (weekly["sku_id"] == sku_id)
        & weekly["week_no"].between(week_no - WINDOW, week_no - 1)
        & (weekly["is_festive_week"] == 0)
    ]["weekly_units"].dropna()
    mean = rows.mean() if len(rows) > 0 else None
    return mean, len(rows)


def baseline(weekly, sku_id, week_no):
    """R2 baseline for a SKU in week week_no. Returns None for a cold-start SKU
    (fewer than 4 non-festive weeks in the window)."""
    mean, n = baseline_stats(weekly, sku_id, week_no)
    return mean if n >= MIN_WEEKS else None


def festive_multipliers(origin, weekly=None):
    """R3 + R4: mean festive ratio per (category, festival_label), using only
    festive weeks with week_no <= origin and only qualifying SKUs."""
    if weekly is None:
        weekly = load_weekly()
    weekly = weekly[weekly["week_no"] <= origin]
    festive = weekly[(weekly["is_festive_week"] == 1) & weekly["weekly_units"].notna()]
    ratios = []
    for r in festive.itertuples():
        base = baseline(weekly, r.sku_id, r.week_no)
        if base is None or base <= 0:
            continue
        ratios.append((r.category, r.festival_label, r.weekly_units / base))
    ratios = pd.DataFrame(ratios, columns=["category", "festival_label", "ratio"])
    out = ratios.groupby(["category", "festival_label"], as_index=False)["ratio"].mean()
    return out.rename(columns={"ratio": "multiplier"})


def make_forecast(origin, weekly=None):
    """R5: forecast weeks origin+1 .. origin+4 for every qualifying SKU.
    Uses only data up to the origin week."""
    if weekly is None:
        weekly = load_weekly()
    weekly = weekly[weekly["week_no"] <= origin]
    mult = festive_multipliers(origin, weekly)
    lookup = {(m.category, m.festival_label): m.multiplier for m in mult.itertuples()}
    cal = load_week_calendar()
    weeks = cal[cal["week_no"].between(origin + 1, origin + HORIZON)]
    category = weekly.groupby("sku_id")["category"].first()
    price = weekly.groupby("sku_id")["price_inr"].first()

    rows = []
    for sku_id in sorted(weekly["sku_id"].unique()):
        base = baseline(weekly, sku_id, origin + 1)
        if base is None:
            continue  # cold-start SKU, handled in E3
        for w in weeks.itertuples():
            label = w.festival_label
            m = 1.0 if pd.isna(label) else lookup[(category[sku_id], label)]
            units = base * m
            rows.append({
                "sku_id": sku_id, "week_no": w.week_no, "week_start": w.week_start,
                "festival_label": label, "baseline_units": base, "multiplier": m,
                "forecast_units": units, "price_inr": price[sku_id],
                "value_inr": units * price[sku_id],
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    ORIGIN = 144
    weekly_all = load_weekly()
    fc = make_forecast(ORIGIN, weekly_all)
    fc.to_csv("outputs/forecast_next4w.csv", index=False)

    print("Rows:", len(fc))
    summary = fc.groupby(["week_no", "week_start", "festival_label"], dropna=False)[
        ["forecast_units", "value_inr"]
    ].sum().round(0)
    print(summary)
    print("Cluster total units:", round(fc["forecast_units"].sum()))
    print("Cluster total INR:", round(fc["value_inr"].sum()))

    all_skus = set(weekly_all[weekly_all["week_no"] <= ORIGIN]["sku_id"])
    print("Cold-start SKUs left out:", sorted(all_skus - set(fc["sku_id"])))