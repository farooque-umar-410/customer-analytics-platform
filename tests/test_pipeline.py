"""
Unit and Integration Tests for Customer Analytics Platform
"""

import unittest
import pandas as pd
import numpy as np

import config
from src.data_generator import generate_synthetic_data
from src.etl_pipeline import ETLPipeline
from src.kpi_engine import KPIEngine
from src.cohort_retention import CohortAnalytics
from src.rfm_segmentation import RFMSegmentation

class TestCustomerAnalyticsPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df_customers, cls.df_transactions = generate_synthetic_data(
            num_customers=100,
            months=6,
            reference_date_str="2026-08-01"
        )
        cls.etl = ETLPipeline(cls.df_customers, cls.df_transactions)
        cls.df_tx_clean = cls.etl.clean_transactions()
        cls.df_cust_features = cls.etl.create_customer_features("2026-08-01")

    def test_data_generation_not_empty(self):
        self.assertGreater(len(self.df_customers), 0)
        self.assertGreater(len(self.df_transactions), 0)

    def test_etl_features(self):
        self.assertIn("recency_days", self.df_cust_features.columns)
        self.assertIn("frequency", self.df_cust_features.columns)
        self.assertIn("monetary_value", self.df_cust_features.columns)
        self.assertIn("is_churned", self.df_cust_features.columns)

    def test_kpi_engine(self):
        engine = KPIEngine(self.df_tx_clean, self.df_cust_features)
        kpis = engine.compute_summary_kpis()
        self.assertIn("Total Revenue (Net)", kpis)
        self.assertIn("LTV / CAC Ratio", kpis)

    def test_cohort_matrix(self):
        cohort_analytics = CohortAnalytics(self.df_tx_clean, self.df_cust_features)
        counts, pct = cohort_analytics.build_monthly_cohort_matrix()
        self.assertFalse(counts.empty)
        self.assertFalse(pct.empty)

    def test_rfm_segmentation(self):
        rfm_engine = RFMSegmentation(self.df_cust_features)
        df_rfm = rfm_engine.compute_rfm_scores()
        self.assertIn("segment", df_rfm.columns)
        self.assertIn("r_score", df_rfm.columns)

if __name__ == "__main__":
    unittest.main()
