"""
Cohort Retention Analytics Module
Builds monthly cohort retention matrices, calculates retention decay rates,
and outputs cohort heatmaps and repeat purchase distributions.
"""

import pandas as pd
import numpy as np

class CohortAnalytics:
    def __init__(self, df_transactions: pd.DataFrame, df_customers: pd.DataFrame):
        self.df_tx = df_transactions.copy()
        self.df_cust = df_customers.copy()

    def build_monthly_cohort_matrix(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        """
        Constructs the Monthly Cohort Retention Matrix (Counts and Percentages).
        - Cohort Month: Month of first transaction
        - Cohort Index: Integer representing months since first transaction (0, 1, 2...)
        """
        tx = self.df_tx[self.df_tx["payment_status"] == "Completed"].copy()
        tx["transaction_date"] = pd.to_datetime(tx["transaction_date"])
        tx["order_month"] = tx["transaction_date"].dt.to_period("M")

        # Determine first purchase month per customer
        first_orders = tx.groupby("customer_id")["order_month"].min().reset_index()
        first_orders.columns = ["customer_id", "cohort_month"]

        tx_merged = pd.merge(tx, first_orders, on="customer_id")

        # Calculate Cohort Index (difference in months)
        tx_merged["cohort_year"] = tx_merged["cohort_month"].apply(lambda x: x.year)
        tx_merged["cohort_month_num"] = tx_merged["cohort_month"].apply(lambda x: x.month)
        tx_merged["order_year"] = tx_merged["order_month"].apply(lambda x: x.year)
        tx_merged["order_month_num"] = tx_merged["order_month"].apply(lambda x: x.month)

        year_diff = tx_merged["order_year"] - tx_merged["cohort_year"]
        month_diff = tx_merged["order_month_num"] - tx_merged["cohort_month_num"]
        tx_merged["cohort_index"] = year_diff * 12 + month_diff

        # Group by cohort_month and cohort_index
        cohort_counts = tx_merged.groupby(["cohort_month", "cohort_index"])["customer_id"].nunique().reset_index()
        
        # Pivot table
        cohort_matrix_counts = cohort_counts.pivot(index="cohort_month", columns="cohort_index", values="customer_id")
        
        # Calculate percentage retention
        cohort_sizes = cohort_matrix_counts.iloc[:, 0]
        cohort_matrix_pct = cohort_matrix_counts.divide(cohort_sizes, axis=0) * 100

        # Convert index to strings for formatting
        cohort_matrix_counts.index = cohort_matrix_counts.index.astype(str)
        cohort_matrix_pct.index = cohort_matrix_pct.index.astype(str)

        return cohort_matrix_counts, cohort_matrix_pct.round(1)

    def calculate_retention_decay(self, cohort_matrix_pct: pd.DataFrame) -> pd.Series:
        """
        Calculates the average retention curve across all cohorts.
        """
        return cohort_matrix_pct.mean(axis=0).round(1)
