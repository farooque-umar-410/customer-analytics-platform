"""
KPI Engine Module
Computes executive-level SaaS & E-commerce growth and unit economics metrics.
"""

import pandas as pd
import numpy as np

class KPIEngine:
    def __init__(self, df_transactions: pd.DataFrame, df_customers: pd.DataFrame):
        self.df_tx = df_transactions.copy()
        self.df_cust = df_customers.copy()

    def compute_summary_kpis(self) -> dict:
        """
        Calculates high-level portfolio KPIs for executive briefings.
        """
        tx_completed = self.df_tx[self.df_tx["payment_status"] == "Completed"]
        tx_refunded = self.df_tx[self.df_tx["payment_status"] == "Refunded"]

        gross_revenue = (self.df_tx["unit_price"] * self.df_tx["quantity"]).sum()
        net_revenue = tx_completed["net_revenue"].sum()
        total_refund_amount = abs(tx_refunded["net_revenue"].sum())
        refund_rate_pct = (total_refund_amount / gross_revenue * 100) if gross_revenue > 0 else 0.0

        total_orders = len(tx_completed)
        total_customers = len(self.df_cust)
        paying_customers = self.df_cust[self.df_cust["frequency"] > 0]
        num_paying_customers = len(paying_customers)
        
        conversion_rate_pct = (num_paying_customers / total_customers * 100) if total_customers > 0 else 0.0
        overall_aov = (net_revenue / total_orders) if total_orders > 0 else 0.0

        active_customers = len(self.df_cust[self.df_cust["status"] == "Active"])
        churned_customers = len(self.df_cust[self.df_cust["status"] == "Churned"])
        churn_rate_pct = (churned_customers / num_paying_customers * 100) if num_paying_customers > 0 else 0.0

        # Unit Economics: CAC and LTV
        avg_cac = self.df_cust["acquisition_cost"].mean()
        avg_ltv = paying_customers["monetary_value"].mean() if num_paying_customers > 0 else 0.0
        ltv_cac_ratio = (avg_ltv / avg_cac) if avg_cac > 0 else 0.0

        kpis = {
            "Total Revenue (Net)": f"${net_revenue:,.2f}",
            "Gross Merchandise Value": f"${gross_revenue:,.2f}",
            "Total Completed Orders": f"{total_orders:,}",
            "Total Acquired Customers": f"{total_customers:,}",
            "Paying Customer Count": f"{num_paying_customers:,}",
            "Lead-to-Customer Conversion": f"{conversion_rate_pct:.1f}%",
            "Average Order Value (AOV)": f"${overall_aov:.2f}",
            "Blended CAC": f"${avg_cac:.2f}",
            "Customer Lifetime Value (LTV)": f"${avg_ltv:.2f}",
            "LTV / CAC Ratio": f"{ltv_cac_ratio:.2f}x",
            "Active Customers": f"{active_customers:,}",
            "Customer Churn Rate": f"{churn_rate_pct:.1f}%",
            "Refund Rate": f"{refund_rate_pct:.2f}%"
        }
        return kpis

    def compute_monthly_revenue_trend(self) -> pd.DataFrame:
        """
        Calculates month-over-month revenue, order volume, and active buyer count.
        """
        tx_valid = self.df_tx[self.df_tx["payment_status"] == "Completed"].copy()
        
        monthly = tx_valid.groupby("year_month").agg(
            monthly_revenue=("net_revenue", "sum"),
            order_volume=("transaction_id", "nunique"),
            unique_buyers=("customer_id", "nunique"),
            aov=("net_revenue", "mean")
        ).reset_index()

        # Calculate MoM Revenue Growth
        monthly["mom_growth_pct"] = monthly["monthly_revenue"].pct_change() * 100
        monthly["mom_growth_pct"] = monthly["mom_growth_pct"].fillna(0.0).round(2)
        return monthly

    def compute_channel_performance(self) -> pd.DataFrame:
        """
        Compares customer acquisition channels across CAC, LTV, Churn, and Total Revenue.
        """
        channel_summary = self.df_cust.groupby("acquisition_channel").agg(
            total_customers=("customer_id", "count"),
            paying_customers=("frequency", lambda x: (x > 0).sum()),
            total_spend=("monetary_value", "sum"),
            avg_ltv=("monetary_value", "mean"),
            avg_cac=("acquisition_cost", "mean"),
            churned_count=("is_churned", "sum")
        ).reset_index()

        channel_summary["conversion_rate_pct"] = (
            channel_summary["paying_customers"] / channel_summary["total_customers"] * 100
        ).round(1)
        channel_summary["ltv_to_cac"] = (
            channel_summary["avg_ltv"] / channel_summary["avg_cac"]
        ).round(2)
        channel_summary["churn_rate_pct"] = (
            channel_summary["churned_count"] / channel_summary["paying_customers"] * 100
        ).round(1)

        return channel_summary.sort_values(by="total_spend", ascending=False)
