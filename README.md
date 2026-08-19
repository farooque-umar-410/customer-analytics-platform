# 📊 Customer Growth, LTV & Retention Analytics Platform

> **An End-to-End Enterprise Analytics Platform for Customer Lifetime Value (CLV), Monthly Cohort Retention, and Algorithmic RFM Behavioral Segmentation.**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.2-150458?style=flat&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive_Dashboards-3F4F75?style=flat&logo=plotly&logoColor=white)](https://plotly.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Clustering-F7931E?style=flat&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 🎯 Executive Overview & Business Value

In SaaS and digital commerce, sustainable growth is driven by **retention**, **monetization**, and **unit economics efficiency** ($LTV : CAC$). 

This platform automates the analytics lifecycle from raw multi-channel transaction logs to C-level executive insights:
- **Unit Economics Health**: Computes Blended CAC, LTV, AOV, Gross Merchandise Value (GMV), and Net Billable Revenue.
- **Cohort Retention Matrices**: Tracks retention decay rates across monthly acquisition vintages to isolate onboarding bottlenecks.
- **RFM Customer Segmentation**: Quantile-based Recency, Frequency, and Monetary scoring mapping users into 9 actionable behavioral cohorts with targeted marketing strategies.
- **Interactive Executive Dashboard**: Standalone interactive HTML report with Plotly charts and key metric scorecards.

---

## 🏗️ Architecture & Data Pipeline

```mermaid
flowchart LR
    A[Raw Multi-Channel Ingestion] --> B[ETL & Feature Pipeline]
    B --> C[Data Cleaning & Deduplication]
    C --> D[Customer Feature Engineering]
    D --> E[KPI & Unit Economics Engine]
    D --> F[Cohort Retention Matrix]
    D --> G[RFM Segmentation & Scoring]
    E --> H[Executive Dashboard & Reports]
    F --> H
    G --> H
```

---

## 🔬 Analytical Methodologies

### 1. Customer Lifetime Value ($LTV$) & Unit Economics
$$\text{LTV} = \frac{\text{Average Order Value (AOV)} \times \text{Purchase Frequency}}{\text{Churn Rate}}$$
$$\text{LTV : CAC Ratio} = \frac{\text{Mean Customer Lifetime Revenue}}{\text{Mean Customer Acquisition Cost}}$$
*Benchmark: A healthy business targets $LTV : CAC \ge 3.0x$.*

### 2. Cohort Retention Indexing
Each transaction is mapped to the customer's acquisition vintage ($Cohort_0$). Subsequent activity is normalized across elapsed months ($M+0, M+1, M+2, \dots$):
$$\text{Retention Rate}_{c, t} = \frac{\text{Active Customers in Cohort } c \text{ at Month } t}{\text{Initial Cohort Size } c} \times 100$$

### 3. Algorithmic RFM Scoring
Customers are binned across 4 quantiles across three dimensions:
- **Recency ($R$)**: Inverted quantile (lower days since last checkout $\to$ Score 4).
- **Frequency ($F$)**: Rank-based quantile (higher transaction count $\to$ Score 4).
- **Monetary ($M$)**: Quantile by total net spend $\to$ Score 4.

Customers are grouped into strategic categories:
- **Champions**: $R \ge 4, F \ge 4, M \ge 4$ (Highest spend & engagement)
- **Loyal Customers**: $R \ge 3, F \ge 3$
- **Potential Loyalists**: $R \ge 3, F \le 2$
- **At Risk / Can't Lose Them**: $R = 1, F \ge 3$ (High-value users lapsing)

---

## 📁 Repository Structure

```
customer_analytics_platform/
├── config.py                  # Project paths, simulation parameters, and configs
├── run_pipeline.py            # Main orchestrator executing ETL -> KPIs -> Dashboard
├── run_dashboard.bat          # 1-click Windows runner to run pipeline & launch dashboard
├── requirements.txt           # Python dependency specifications
├── .gitignore                 # Standard Python & data gitignore
│
├── data/
│   ├── raw/                   # Raw customer profiles and transaction streams
│   └── processed/             # Cleaned transactions & engineered feature sets
│
├── src/
│   ├── __init__.py
│   ├── data_generator.py      # Synthetic multi-cohort transactional data generator
│   ├── etl_pipeline.py        # Cleaning, anomaly handling, and feature extraction
│   ├── kpi_engine.py          # Executive KPIs, MoM growth trends, and channel ROI
│   ├── cohort_retention.py    # Monthly cohort matrix construction and decay modeling
│   ├── rfm_segmentation.py    # RFM quantile scoring & strategic playbook mapping
│   └── dashboard_generator.py # Plotly standalone HTML dashboard compiler
│
├── reports/
│   ├── executive_dashboard.html # Generated interactive visual dashboard
│   └── executive_summary.md    # Generated executive briefing document
│
└── tests/
    └── test_pipeline.py       # Automated unit and integration test suite
```

---

## 🚀 Quickstart Guide

### Prerequisites
- Python 3.10+
- Git

### Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/customer-analytics-platform.git
   cd customer-analytics-platform
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the complete analytics pipeline:**
   ```bash
   python run_pipeline.py
   ```

4. **View the interactive dashboard:**
   - Double-click `run_dashboard.bat` (on Windows) or open `reports/executive_dashboard.html` in any web browser.

5. **Run automated tests:**
   ```bash
   python -m unittest discover tests
   ```

---

## 📈 Sample Strategic Insights & Output

- **Executive KPI Cards**: Real-time visibility into net revenue, GMV, blended CAC, LTV/CAC ratio, and churn rate.
- **Cohort Heatmap**: Visualizes user drop-off over an 18-month timeline to evaluate product stickiness.
- **Channel ROI Bubble Chart**: Identifies which acquisition sources generate the highest long-term customer value.
- **RFM Distribution**: Provides revenue share breakdowns per customer tier to prioritize retention campaigns.

---

## 👤 Author
**Senior Data Analyst Portfolio Project**  
*Open for collaboration, data modeling discussions, and analytics engineering.*
