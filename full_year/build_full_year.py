"""Clean the full UCI Online Retail dataset and build dashboard tables.

Input : 'Online Retail.xlsx' from https://archive.ics.uci.edu/dataset/352/online+retail (541,909 rows, CC BY 4.0).
        Download it and pass its path:  python build_full_year.py "path/to/Online Retail.xlsx"
Output: outputs/*.json (dashboard tables) and outputs/cleaning_log.json.
"""
import json
import os
import sys
import pandas as pd

SELF = open(__file__, encoding="utf-8").read()
SRC = sys.argv[1] if len(sys.argv) > 1 else "Online Retail.xlsx"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
df = pd.read_excel(SRC)
log = {"raw_rows": len(df)}

# 1. exact duplicates
df = df.drop_duplicates()
log["after_dedup"] = len(df)

# 2. restore missing descriptions from the same stock code
known = df.dropna(subset=["Description"]).groupby("StockCode")["Description"].agg(lambda s: s.mode().iat[0])
miss = df["Description"].isna()
df.loc[miss, "Description"] = df.loc[miss, "StockCode"].map(known)
log["descriptions_restored"] = int(miss.sum() - df["Description"].isna().sum())

# 3. drop zero/negative price lines (stock adjustments, damages, bad-debt entries)
bad_price = df["UnitPrice"] <= 0
log["dropped_price_le_0"] = int(bad_price.sum())
df = df[~bad_price].copy()

# 4. separate non-product lines (postage, fees, manual, discount, bank charges)
NON_PRODUCT = {"POST", "DOT", "M", "D", "C2", "BANK CHARGES", "AMAZONFEE", "CRUK", "PADS", "S", "B"}
df["StockCode"] = df["StockCode"].astype(str).str.upper().str.strip()
df["IsProduct"] = ~df["StockCode"].isin(NON_PRODUCT)
log["non_product_lines"] = int((~df["IsProduct"]).sum())
df = df[df["IsProduct"]].copy()

df["Description"] = df["Description"].fillna("(no description)").str.strip()
df["IsReturn"] = df["InvoiceNo"].astype(str).str.startswith("C")
df["Value"] = df["Quantity"] * df["UnitPrice"]
df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
df["Market"] = df["Country"].where(df["Country"] == "United Kingdom", "International").replace("United Kingdom", "UK")
log["clean_rows"] = len(df)
log["missing_customer_rows"] = int(df["CustomerID"].isna().sum())
log["period"] = [str(df["InvoiceDate"].min()), str(df["InvoiceDate"].max())]

sales = df[~df["IsReturn"]]
rets = df[df["IsReturn"]]
MARKETS = {"All": df.index == df.index, "UK": df["Market"] == "UK", "International": df["Market"] == "International"}


def r2(x):
    return round(float(x), 2)


def kpis(d):
    s, r = d[~d["IsReturn"]], d[d["IsReturn"]]
    cust = s.dropna(subset=["CustomerID"])
    orders_per_c = cust.groupby("CustomerID")["InvoiceNo"].nunique()
    return {
        "revenue": r2(s["Value"].sum()),
        "returns": r2(r["Value"].sum()),
        "net": r2(d["Value"].sum()),
        "orders": int(s["InvoiceNo"].nunique()),
        "customers": int(cust["CustomerID"].nunique()),
        "units": int(s["Quantity"].sum()),
        "aov": r2(s["Value"].sum() / s["InvoiceNo"].nunique()),
        "return_rate": round(float(-r["Value"].sum() / s["Value"].sum() * 100), 1),
        "repeat_rate": round(float((orders_per_c > 1).mean() * 100), 1),
        "countries": int(d["Country"].nunique()),
    }


kpi_rows, monthly, products, heat = [], [], [], []
DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
for name, mask in MARKETS.items():
    d = df[mask]
    kpi_rows.append({"Market": name, **kpis(d)})
    s = d[~d["IsReturn"]]
    g = d.groupby("Month")
    for m, gm in g:
        sm = gm[~gm["IsReturn"]]
        monthly.append({"Market": name, "Month": m, "Revenue": r2(sm["Value"].sum()), "Net": r2(gm["Value"].sum()),
                        "Orders": int(sm["InvoiceNo"].nunique()), "Customers": int(sm["CustomerID"].nunique())})
    p = s.groupby("Description").agg(Units=("Quantity", "sum"), Revenue=("Value", "sum"), Orders=("InvoiceNo", "nunique"))
    p = p.sort_values("Revenue", ascending=False).head(10)
    tot = s["Value"].sum()
    for desc, row in p.iterrows():
        products.append({"Market": name, "Product": desc, "Units": int(row.Units), "Revenue": r2(row.Revenue),
                         "Orders": int(row.Orders), "Share": round(float(row.Revenue / tot * 100), 1)})
    hh = s.assign(Weekday=s["InvoiceDate"].dt.dayofweek, Hour=s["InvoiceDate"].dt.hour).groupby(["Weekday", "Hour"])["Value"].sum()
    for (wd, h), v in hh.items():
        heat.append({"Market": name, "Weekday": DOW[wd], "WeekdayNo": int(wd), "Hour": int(h), "Revenue": r2(v)})

countries = (sales.groupby("Country").agg(Revenue=("Value", "sum"), Orders=("InvoiceNo", "nunique"), Customers=("CustomerID", "nunique"))
             .sort_values("Revenue", ascending=False).reset_index())
country_rows = [{"Country": c.Country, "Revenue": r2(c.Revenue), "Orders": int(c.Orders), "Customers": int(c.Customers)} for c in countries.itertuples()]

# RFM on customers with an ID (sales only), snapshot = day after last invoice
cs = sales.dropna(subset=["CustomerID"])
snap = df["InvoiceDate"].max() + pd.Timedelta(days=1)
rfm = cs.groupby("CustomerID").agg(R=("InvoiceDate", lambda x: (snap - x.max()).days), F=("InvoiceNo", "nunique"), M=("Value", "sum"))
rfm["r"] = pd.qcut(rfm["R"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
rfm["f"] = pd.qcut(rfm["F"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["m"] = pd.qcut(rfm["M"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)


def seg(row):
    if row.r >= 3 and row.f >= 3 and row.m >= 3:
        return "Champions"
    if row.f >= 3 and row.m >= 3:
        return "Loyal, slipping"
    if row.r >= 3 and row.f <= 2:
        return "New / promising"
    if row.r <= 2 and row.f <= 2 and row.m <= 2:
        return "Lost"
    return "Needs attention"


rfm["Segment"] = rfm.apply(seg, axis=1)
seg_order = ["Champions", "Loyal, slipping", "Needs attention", "New / promising", "Lost"]
sg = rfm.groupby("Segment").agg(Customers=("R", "size"), Revenue=("M", "sum"), Recency=("R", "mean"), Frequency=("F", "mean"))
rev_tot = rfm["M"].sum()
rfm_rows = [{"Segment": s, "Customers": int(sg.loc[s, "Customers"]), "Revenue": r2(sg.loc[s, "Revenue"]),
             "RevenueShare": round(float(sg.loc[s, "Revenue"] / rev_tot * 100), 1),
             "AvgRecencyDays": round(float(sg.loc[s, "Recency"]), 0), "AvgOrders": round(float(sg.loc[s, "Frequency"]), 1)}
            for s in seg_order if s in sg.index]
log["rfm_customers"] = int(len(rfm))

meta = [{"label": "build_full_year.py", "value": SELF, "type": "code", "lang": "python"},
        {"label": "Input", "value": "Online Retail.xlsx (UCI ML Repository, id 352, CC BY 4.0), 541,909 rows"}]
for name, rows in [("kpis", kpi_rows), ("monthly", monthly), ("products", products), ("heat", heat),
                   ("countries", country_rows), ("rfm", rfm_rows)]:
    with open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump({"rows": rows, "meta": meta}, f, ensure_ascii=False)
with open(os.path.join(OUT, "cleaning_log.json"), "w") as f:
    json.dump(log, f, indent=1)
print(json.dumps(log, indent=1))
print(json.dumps(kpi_rows, indent=1))
print(rfm_rows)
