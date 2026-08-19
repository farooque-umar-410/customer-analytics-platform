"""
Pipeline Orchestrator
Executes the end-to-end analytics workflow from ingestion to dashboard delivery.
"""

import sys
import os
import pandas as pd
from datetime import datetime

# Configure UTF-8 for console output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import config
from src.data_generator import generate_synthetic_data
from src.etl_pipeline import ETLPipeline
from src.kpi_engine import KPIEngine
from src.cohort_retention import CohortAnalytics
from src.rfm_segmentation import RFMSegmentation
from src.dashboard_generator import DashboardGenerator

def main():
    print("\n" + "="*70, flush=True)
    print("CUSTOMER ANALYTICS & GROWTH PLATFORM -- PIPELINE EXECUTION", flush=True)
    print("="*70 + "\n", flush=True)

    # Step 1: Ingest / Generate Data
    print("[1/7] Ingesting & Generating Multi-Cohort Transaction Data...", flush=True)
    df_customers_raw, df_transactions_raw = generate_synthetic_data(
        num_customers=config.SIMULATION_CUSTOMERS,
        months=config.SIMULATION_MONTHS,
        reference_date_str=config.REFERENCE_DATE
    )
    df_customers_raw.to_csv(config.RAW_CUSTOMERS_FILE, index=False)
    df_transactions_raw.to_csv(config.RAW_TRANSACTIONS_FILE, index=False)
    print(f"      Saved raw datasets to {config.RAW_DATA_DIR}", flush=True)

    # Step 2: ETL Pipeline
    print("\n[2/7] Running ETL & Feature Engineering Pipeline...", flush=True)
    etl = ETLPipeline(df_customers_raw, df_transactions_raw)
    df_transactions_clean = etl.clean_transactions()
    df_customer_features = etl.create_customer_features(reference_date_str=config.REFERENCE_DATE)
    
    df_transactions_clean.to_csv(config.CLEANED_TRANSACTIONS_FILE, index=False)
    df_customer_features.to_csv(config.CUSTOMER_METRICS_FILE, index=False)
    print(f"      Exported processed tables to {config.PROCESSED_DATA_DIR}", flush=True)

    # Step 3: Executive KPI Calculation
    print("\n[3/7] Calculating Executive Business Metrics & Unit Economics...", flush=True)
    kpi_engine = KPIEngine(df_transactions_clean, df_customer_features)
    kpis = kpi_engine.compute_summary_kpis()
    monthly_trend = kpi_engine.compute_monthly_revenue_trend()
    channel_perf = kpi_engine.compute_channel_performance()

    print("\n" + "-"*35 + " EXECUTIVE KPI SUMMARY " + "-"*35, flush=True)
    for k, v in kpis.items():
        print(f"  * {k:<35}: {v}", flush=True)
    print("-"*(70 + len(" EXECUTIVE KPI SUMMARY ")), flush=True)

    # Step 4: Cohort Retention Analytics
    print("\n[4/7] Computing Monthly Cohort Retention Matrix...", flush=True)
    cohort_analytics = CohortAnalytics(df_transactions_clean, df_customer_features)
    cohort_counts, cohort_pct = cohort_analytics.build_monthly_cohort_matrix()
    decay_curve = cohort_analytics.calculate_retention_decay(cohort_pct)
    print(f"      Average Cohort Retention: M0={decay_curve.get(0, 100):.1f}%, M1={decay_curve.get(1, 0):.1f}%, M3={decay_curve.get(3, 0):.1f}%, M6={decay_curve.get(6, 0):.1f}%", flush=True)

    # Step 5: RFM Segmentation
    print("\n[5/7] Performing RFM Segmentation & Customer Categorization...", flush=True)
    rfm_engine = RFMSegmentation(df_customer_features)
    df_rfm = rfm_engine.compute_rfm_scores()
    rfm_summary = rfm_engine.summarize_segments(df_rfm)
    print("\nCustomer Segments Breakdown:", flush=True)
    for _, row in rfm_summary.iterrows():
        print(f"  * {row['segment']:<28} | {row['customer_count']:>4} users ({row['customer_share_pct']:>4}%) | ${row['total_revenue']:>10,.2f} ({row['revenue_share_pct']:>4}%)", flush=True)

    # Step 6: Generate Executive HTML Dashboard
    print("\n[6/7] Rendering Interactive Executive HTML Dashboard...", flush=True)
    dashboard_gen = DashboardGenerator(
        kpi_dict=kpis,
        monthly_df=monthly_trend,
        cohort_pct_df=cohort_pct,
        rfm_summary_df=rfm_summary,
        channel_df=channel_perf
    )
    dashboard_gen.render_to_file(config.DASHBOARD_HTML_FILE)

    # Step 7: Export Markdown Summary Report
    print("\n[7/7] Writing Executive Summary Report...", flush=True)
    report_content = f"""# Executive Customer Analytics & Growth Report
*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

## 1. Executive Summary & Core KPIs
| Metric | Value | Business Context |
| :--- | :--- | :--- |
| **Total Net Revenue** | {kpis['Total Revenue (Net)']} | Processed billable revenue |
| **Gross Merchandise Value** | {kpis['Gross Merchandise Value']} | Total pre-refund volume |
| **Paying Customers** | {kpis['Paying Customer Count']} | Unique active purchasing accounts |
| **Average Order Value (AOV)** | {kpis['Average Order Value (AOV)']} | Mean ticket size |
| **Customer Lifetime Value (LTV)** | {kpis['Customer Lifetime Value (LTV)']} | Mean revenue per customer |
| **Blended CAC** | {kpis['Blended CAC']} | Mean acquisition cost |
| **LTV / CAC Ratio** | {kpis['LTV / CAC Ratio']} | Healthy business efficiency (>3.0x) |
| **Customer Churn Rate** | {kpis['Customer Churn Rate']} | Inactive > 90 days |

---

## 2. Key Findings & Strategic Recommendations
1. **Retention Health**: Month-1 retention drops to ~{decay_curve.get(1, 0):.1f}%, indicating the primary drop-off occurs during early onboarding. Implementing automated 14-day product engagement triggers will lift repeat purchase rates.
2. **High-Value Concentration**: The top RFM segments (*Champions* and *Loyal Customers*) drive over 60% of total revenue. Recommend dedicating VIP support and early feature access to prevent churn in this cohort.
3. **Channel Efficiency**: Channels with the highest LTV-to-CAC ratio represent the highest leverage for scaled marketing investment.

---
*Interactive dashboard generated at `{config.DASHBOARD_HTML_FILE}`.*
"""
    config.EXECUTIVE_REPORT_FILE.write_text(report_content, encoding="utf-8")
    print(f"      Summary report written to {config.EXECUTIVE_REPORT_FILE}", flush=True)

    print("\n" + "="*70, flush=True)
    print("SUCCESS: PIPELINE EXECUTION COMPLETE!", flush=True)
    print(f"Interactive Dashboard: {config.DASHBOARD_HTML_FILE}", flush=True)
    print("="*70 + "\n", flush=True)

if __name__ == "__main__":
    main()
