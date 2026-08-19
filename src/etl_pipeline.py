"""
ETL Pipeline Module
Handles raw data ingestion, schema cleaning, data normalization, outlier flagging,
and transformation into business-ready analytical datasets.
"""

import pandas as pd
import numpy as np

class ETLPipeline:
    def __init__(self, df_customers_raw: pd.DataFrame, df_transactions_raw: pd.DataFrame):
        self.customers_raw = df_customers_raw.copy()
        self.transactions_raw = df_transactions_raw.copy()
        self.cleaned_transactions = None
        self.customer_features = None

    def clean_transactions(self) -> pd.DataFrame:
        """
        Cleans transaction logs:
        - Parses and standardizes timestamps
        - Filters out uncompleted or corrupted transactions
        - Computes net billable revenue
        - Removes duplicate records
        """
        df = self.transactions_raw.copy()
        
        # Standardize timestamps
        df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        df["year_month"] = df["transaction_date"].dt.to_period("M").astype(str)
        df["day_of_week"] = df["transaction_date"].dt.day_name()
        
        # Deduplication
        initial_len = len(df)
        df = df.drop_duplicates(subset=["transaction_id"])
        
        # Filter for successful financial transactions (exclude Failed)
        df_valid = df[df["payment_status"].isin(["Completed", "Refunded"])].copy()
        
        # Ensure positive quantities and numerical validity
        df_valid["quantity"] = df_valid["quantity"].fillna(1).astype(int)
        df_valid["net_revenue"] = pd.to_numeric(df_valid["net_revenue"], errors="coerce").fillna(0.0)
        
        self.cleaned_transactions = df_valid
        print(f"[ETL] Cleaned transactions: {len(self.cleaned_transactions)} valid records (from {initial_len} raw).")
        return self.cleaned_transactions

    def create_customer_features(self, reference_date_str: str = "2026-08-01") -> pd.DataFrame:
        """
        Aggregates transaction behavior to customer-level metrics:
        - Recency (days since last purchase)
        - Frequency (total successful transactions)
        - Monetary (total net spend)
        - Average Order Value (AOV)
        - Customer Lifespan & Tenure (days)
        - Churn Status
        """
        if self.cleaned_transactions is None:
            self.clean_transactions()

        ref_date = pd.to_datetime(reference_date_str)
        df_tx = self.cleaned_transactions[self.cleaned_transactions["payment_status"] == "Completed"].copy()
        
        # Customer level aggregation
        agg_dict = {
            "transaction_date": ["min", "max"],
            "transaction_id": "nunique",
            "net_revenue": ["sum", "mean"]
        }
        
        cust_agg = df_tx.groupby("customer_id").agg(agg_dict)
        cust_agg.columns = ["first_purchase_date", "last_purchase_date", "frequency", "monetary_value", "aov"]
        cust_agg = cust_agg.reset_index()

        # Merge with demographic customer attributes
        df_cust = self.customers_raw.copy()
        df_cust["signup_date"] = pd.to_datetime(df_cust["signup_date"])
        
        merged = pd.merge(df_cust, cust_agg, on="customer_id", how="left")
        
        # Impute non-purchasers
        merged["frequency"] = merged["frequency"].fillna(0).astype(int)
        merged["monetary_value"] = merged["monetary_value"].fillna(0.0)
        merged["aov"] = merged["aov"].fillna(0.0)
        
        # Compute Recency & Tenure in days
        merged["recency_days"] = (ref_date - merged["last_purchase_date"]).dt.days.fillna(999).astype(int)
        merged["tenure_days"] = (ref_date - merged["signup_date"]).dt.days.astype(int)

        # Churn definition: Inactive for > 90 days or never purchased after 60 days
        merged["is_churned"] = (merged["recency_days"] > 90) | ((merged["frequency"] == 0) & (merged["tenure_days"] > 60))
        merged["status"] = np.where(merged["frequency"] == 0, "Non-Buyer", np.where(merged["is_churned"], "Churned", "Active"))

        # Customer ROI (Monetary Value / Acquisition Cost)
        merged["cac_ratio"] = np.where(
            merged["acquisition_cost"] > 0,
            np.round(merged["monetary_value"] / merged["acquisition_cost"], 2),
            0.0
        )

        self.customer_features = merged
        print(f"[ETL] Engineered feature set for {len(self.customer_features)} customers.")
        return self.customer_features
