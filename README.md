# Online Retail — Data Cleaning & Sales Analysis

A portfolio project on the public UCI Online Retail dataset: a UK online gift shop's transactions from December 2010 to December 2011. It has two parts:

1. **Full-year analysis** (`full_year/`): all 541,909 rows cleaned with Python and pandas, then monthly revenue, customer segments (RFM), international markets and order timing.
2. **Cleaning walkthrough on a 5,000-row sample** (notebook in the repo root): a step-by-step cleaning exercise on the first 5,000 records.

![Overview](full_year/images/01_title.jpg)

## Power BI dashboard

![Power BI dashboard](powerbi/images/01_dashboard.png)

Full-year view of 531,236 clean order lines (December 2010 – December 2011).

- **£10.2M revenue**, **19,773 orders**, **4,334 customers**, 65.3% repeat customers, 4.6% returns.
- A market slicer switches every KPI and chart between all markets, the UK and international customers.
- Customer segments (RFM) cover customers with an ID across all markets.

![How the data was cleaned](powerbi/images/02_how_the_data_was_cleaned.png)

**File:** [`powerbi/OnlineRetail.pbix`](powerbi/OnlineRetail.pbix). Open the `.pbix` in the free [Power BI Desktop](https://powerbi.microsoft.com/desktop/); the data is stored inside the file, so no setup is needed. Page 2 lists every cleaning decision.

## Part 1 — Full-year analysis

### Headline results

| Metric | Value |
|---|---|
| Revenue (sales invoices) | £10,247,905.13 |
| Net value after returns | £9,772,003.97 |
| Orders | 19,773 |
| Customers with an ID | 4,334 in 38 countries |
| Customers who ordered more than once | 65.3% |
| Return rate (returns ÷ sales) | 4.6% |

**What the data says**

- **Seasonality:** revenue was lowest in February 2011 (£0.51M) and almost tripled by November 2011 (£1.45M), the run-up to Christmas. December 2011 holds only 1–9 December.
- **Customer concentration:** about 30% of customers (1,311 "Champions" in the RFM model) bring about 73% of customer revenue.
- **International markets:** the Netherlands leads abroad with £283,889 from only 9 customers; Ireland follows with £270,851 from 3 customers. A few large buyers carry each market.
- **Timing:** the busiest slot is Tuesday around 10:00; orders concentrate on weekday working hours.
- **Win-back list:** 1,247 customers fall in the "Lost" segment, with about 194 days since their last order on average.

| Season | Customers |
|---|---|
| ![Monthly revenue](full_year/images/02_season.jpg) | ![RFM](full_year/images/03_core.jpg) |
| **Abroad** | **Timing** |
| ![International](full_year/images/04_abroad.jpg) | ![Heatmap](full_year/images/05_heat.jpg) |

A 42-second summary video is in [`full_year/online_retail_story.mp4`](full_year/online_retail_story.mp4).

### Cleaning steps (all documented in `full_year/build_full_year.py`)

| Step | Rows |
|---|---|
| Raw file | 541,909 |
| Exact duplicate rows removed | −5,268 |
| Missing descriptions restored from the same stock code | 1,342 restored |
| Zero or negative price lines removed (stock adjustments, damages, bad-debt entries) | −2,512 |
| Non-product lines removed (postage, fees, manual entries, discounts, bank charges) | −2,893 |
| **Clean lines** | **531,236** |

- Revenue = quantity × unit price on sales invoices. Invoices starting with `C` are cancellations and are counted as returns.
- 131,580 clean lines have no customer ID. They count toward revenue but not toward customer figures or RFM.
- **RFM:** each customer gets quartile scores for recency (days since last order), frequency (distinct orders) and monetary value (spend). Champions score in the top half on all three; Lost customers in the bottom half on all three.

### Run it

```bash
python -m pip install -r requirements.txt
# download "Online Retail.xlsx" from https://archive.ics.uci.edu/dataset/352/online+retail
python full_year/build_full_year.py "path/to/Online Retail.xlsx"
```

The script writes the dashboard tables to `full_year/outputs/` (`kpis`, `monthly`, `products`, `heat`, `countries`, `rfm`) and the row counts above to `cleaning_log.json`. The raw Excel file (23 MB) is not stored in this repository.

## Part 2 — Cleaning walkthrough on a 5,000-row sample

`online-retail-cleaning.ipynb` cleans the first 5,000 records (`Online Retail 5000.xlsx`, 1–2 December 2010):

- 5,000 records → 4,921 after removing 79 identical extra rows
- 4 descriptions restored from matching product codes; 8 still missing
- Net transaction value £101,897.38 (positive £103,763.71, negative −£1,866.33); the UK contributes about 96.06%
- Top product code 22423, REGENCY CAKESTAND 3 TIER, at £3,480.09

Charts: [top five countries](top_5_countries.png), [top five products](top-5-prouduct.png), [daily net transaction value](daily%20net%20transaction.png).

This sample covers two days only, so it shows the cleaning method rather than business trends. Part 1 answers the business questions.

## Limits

- Amounts are transaction values, **not profit**; the data has no costs.
- Removing identical rows is an analytical assumption, not proof that each was a recording error.
- Customer figures cover only lines with a customer ID (about 75% of clean lines).
- RFM uses quartiles inside this dataset; the segment names describe relative behaviour, not a business definition.
- This is a project on public data, not paid work for a client.

## Source and attribution

UCI Machine Learning Repository, Online Retail (id 352), credited to Daqing Chen. DOI: https://doi.org/10.24432/C5BW33. License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

---

### ملخص عربي

مشروع على بيانات متجر هدايا بريطاني أونلاين لمدة سنة كاملة (541,909 سطر). تم تنظيف البيانات بـ Python وpandas: حذف 5,268 سطر مكرر، واسترجاع 1,342 وصف منتج، واستبعاد سطور التسويات والرسوم، فبقي 531,236 سطرًا. أهم النتائج: الإيراد 10.25 مليون جنيه إسترليني، وتضاعف تقريبًا 3 مرات من فبراير إلى نوفمبر، وحوالي 30% من العملاء يحققون حوالي 73% من إيراد العملاء. الجزء الثاني تمرين تنظيف على أول 5,000 سجل فقط. القيم قيم عمليات وليست ربحًا.

**Author:** Abdo Elmenem Mohamed — Data Analyst & Aspiring Data Scientist · [Portfolio](https://abdo-elmenem-portfolio.vercel.app/)
