"""
RFM Segmentation Engine
Implements Recency, Frequency, and Monetary scoring, behavioral customer segmentation,
and strategic marketing playbook mappings.
"""

import pandas as pd
import numpy as np

class RFMSegmentation:
    def __init__(self, df_customer_features: pd.DataFrame):
        self.df_cust = df_customer_features[df_customer_features["frequency"] > 0].copy()

    def compute_rfm_scores(self) -> pd.DataFrame:
        """
        Computes R, F, and M scores (1-4 quantiles) and assigns behavioral segments.
        Note: Recency is inverted (lower days = higher score).
        """
        df = self.df_cust.copy()

        # Recency score (1 to 4, 4 is most recent / lowest recency_days)
        # Using qcut with duplicate handling
        try:
            df["r_score"] = pd.qcut(df["recency_days"], q=4, labels=[4, 3, 2, 1])
        except ValueError:
            df["r_score"] = pd.cut(df["recency_days"], bins=4, labels=[4, 3, 2, 1])

        # Frequency score (1 to 4, 4 is highest frequency)
        # Rank-based binning to handle repetitive low integers
        df["f_score"] = pd.qcut(df["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4])

        # Monetary score (1 to 4, 4 is highest monetary value)
        df["m_score"] = pd.qcut(df["monetary_value"].rank(method="first"), q=4, labels=[1, 2, 3, 4])

        # Convert to int
        df["r_score"] = df["r_score"].astype(int)
        df["f_score"] = df["f_score"].astype(int)
        df["m_score"] = df["m_score"].astype(int)

        # Composite RFM String & Average Score
        df["rfm_code"] = df["r_score"].astype(str) + df["f_score"].astype(str) + df["m_score"].astype(str)
        df["rfm_composite"] = ((df["r_score"] + df["f_score"] + df["m_score"]) / 3.0).round(2)

        # Map to Industry-Standard Customer Segments
        def assign_segment(row):
            r = row["r_score"]
            f = row["f_score"]
            m = row["m_score"]

            if r >= 4 and f >= 4 and m >= 4:
                return "Champions"
            elif r >= 3 and f >= 3:
                return "Loyal Customers"
            elif r >= 4 and f <= 2:
                return "Recent / New Customers"
            elif r >= 3 and f <= 2:
                return "Potential Loyalists"
            elif r == 2 and f >= 3:
                return "Customers Needing Attention"
            elif r == 2 and f <= 2:
                return "About to Sleep"
            elif r == 1 and f >= 3:
                return "At Risk (High Value)"
            elif r == 1 and f <= 2 and m >= 3:
                return "Can't Lose Them"
            else:
                return "Hibernating / Inactive"

        df["segment"] = df.apply(assign_segment, axis=1)

        # Strategic Playbook Recommendations
        strategies = {
            "Champions": "VIP perks, early product access, advocacy & referral incentives.",
            "Loyal Customers": "Cross-sell higher tiers, loyalty rewards, feature upsell.",
            "Recent / New Customers": "Personalized onboarding, product activation checklists.",
            "Potential Loyalists": "Offer membership benefits, time-limited upgrade discounts.",
            "Customers Needing Attention": "Reactivation campaigns, customer success check-ins.",
            "About to Sleep": "Win-back discount offers, survey on missing features.",
            "At Risk (High Value)": "Direct executive outreach, tailored renewal packages.",
            "Can't Lose Them": "Aggressive win-back campaigns, dedicated support review.",
            "Hibernating / Inactive": "Standard low-cost email reactivation or archive."
        }
        df["recommended_action"] = df["segment"].map(strategies)

        return df

    def summarize_segments(self, df_rfm: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregates segment sizes, revenue share, and average metrics.
        """
        summary = df_rfm.groupby("segment").agg(
            customer_count=("customer_id", "count"),
            total_revenue=("monetary_value", "sum"),
            avg_recency=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary_value", "mean"),
            avg_aov=("aov", "mean")
        ).reset_index()

        total_rev = summary["total_revenue"].sum()
        total_cust = summary["customer_count"].sum()

        summary["revenue_share_pct"] = (summary["total_revenue"] / total_rev * 100).round(1)
        summary["customer_share_pct"] = (summary["customer_count"] / total_cust * 100).round(1)
        summary["avg_recency"] = summary["avg_recency"].round(1)
        summary["avg_frequency"] = summary["avg_frequency"].round(1)
        summary["avg_monetary"] = summary["avg_monetary"].round(2)
        summary["avg_aov"] = summary["avg_aov"].round(2)

        return summary.sort_values(by="total_revenue", ascending=False)
