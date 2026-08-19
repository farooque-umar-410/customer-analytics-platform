"""
Synthetic Data Generator
Generates realistic multi-cohort e-commerce & SaaS transaction data with realistic
seasonality, repeat purchase rates, channel acquisition, and customer churn.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

def generate_synthetic_data(num_customers: int = 2500, months: int = 18, reference_date_str: str = "2026-08-01") -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Generates synthetic customers and transactions datasets.
    """
    np.random.seed(42)
    random.seed(42)

    end_date = pd.to_datetime(reference_date_str)
    start_date = end_date - pd.DateOffset(months=months)

    print(f"[1/4] Simulating {num_customers} customers acquired between {start_date.strftime('%Y-%m-%d')} and {end_date.strftime('%Y-%m-%d')}...")

    # Customer Profiles
    channels = ["Organic Search", "Paid Social", "Google Ads", "Email Referral", "Direct / Word-of-Mouth"]
    channel_weights = [0.30, 0.25, 0.20, 0.15, 0.10]
    
    geos = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East"]
    geo_weights = [0.45, 0.25, 0.18, 0.07, 0.05]

    customer_tiers = ["Standard", "Plus", "Enterprise"]
    tier_weights = [0.70, 0.22, 0.08]

    # Generate registration dates (exponential growth curve)
    days_range = (end_date - start_date).days
    growth_weights = np.linspace(0.6, 1.4, days_range)
    growth_probs = growth_weights / growth_weights.sum()
    signup_day_offsets = np.random.choice(days_range, size=num_customers, p=growth_probs)

    customer_ids = [f"CUST-{10000 + i}" for i in range(num_customers)]
    signup_dates = [start_date + timedelta(days=int(offset)) for offset in signup_day_offsets]
    
    df_customers = pd.DataFrame({
        "customer_id": customer_ids,
        "signup_date": signup_dates,
        "acquisition_channel": np.random.choice(channels, size=num_customers, p=channel_weights),
        "region": np.random.choice(geos, size=num_customers, p=geo_weights),
        "plan_tier": np.random.choice(customer_tiers, size=num_customers, p=tier_weights),
        "acquisition_cost": np.round(np.random.normal(loc=45.0, scale=12.0, size=num_customers).clip(15, 120), 2)
    })

    # Generate Transactions
    print("[2/4] Simulating multi-month customer transactions, repeats, and retention...")
    categories = ["Analytics Suite", "Data Integration", "Cloud Storage Addon", "Support SLA", "API Connector"]
    category_base_prices = {"Analytics Suite": 120.0, "Data Integration": 85.0, "Cloud Storage Addon": 35.0, "Support SLA": 150.0, "API Connector": 50.0}

    transactions = []
    tx_id_counter = 50000

    for _, cust in df_customers.iterrows():
        c_id = cust["customer_id"]
        c_signup = cust["signup_date"]
        c_tier = cust["plan_tier"]
        c_channel = cust["acquisition_channel"]

        # Base loyalty tendency
        if c_tier == "Enterprise":
            tx_frequency_lambda = 0.8  # high frequency
            spend_multiplier = 2.5
            churn_risk = 0.08
        elif c_tier == "Plus":
            tx_frequency_lambda = 0.5
            spend_multiplier = 1.4
            churn_risk = 0.20
        else:
            tx_frequency_lambda = 0.3
            spend_multiplier = 1.0
            churn_risk = 0.40

        # Channel impact on retention
        if c_channel in ["Email Referral", "Organic Search"]:
            churn_risk *= 0.75

        curr_date = c_signup + timedelta(days=random.randint(0, 3))
        
        while curr_date < end_date:
            # Check if churned
            if random.random() < (churn_risk / 12.0):  # Monthly churn probability check
                break

            # Product selection
            cat = random.choice(categories)
            base_p = category_base_prices[cat]
            qty = random.choices([1, 2, 3, 5], weights=[0.7, 0.2, 0.07, 0.03])[0]
            
            # Pricing with variance & tier multiplier
            unit_price = round(base_p * spend_multiplier * np.random.uniform(0.9, 1.15), 2)
            discount_pct = random.choices([0.0, 0.05, 0.10, 0.20], weights=[0.6, 0.2, 0.15, 0.05])[0]
            gross_amount = round(qty * unit_price, 2)
            net_amount = round(gross_amount * (1.0 - discount_pct), 2)

            # Status (Completed, Refunded, Failed)
            status = random.choices(["Completed", "Refunded", "Failed"], weights=[0.94, 0.04, 0.02])[0]

            transactions.append({
                "transaction_id": f"TXN-{tx_id_counter}",
                "customer_id": c_id,
                "transaction_date": curr_date,
                "product_category": cat,
                "quantity": qty,
                "unit_price": unit_price,
                "discount_rate": discount_pct,
                "net_revenue": net_amount if status == "Completed" else (0.0 if status == "Failed" else -net_amount),
                "payment_status": status,
                "device_type": random.choice(["Desktop", "Mobile Web", "Tablet"])
            })
            tx_id_counter += 1

            # Next transaction interval in days
            days_next = int(np.random.exponential(scale=30.0 / tx_frequency_lambda)) + 1
            curr_date += timedelta(days=days_next)

    df_transactions = pd.DataFrame(transactions)
    print(f"Generated {len(df_customers)} customers and {len(df_transactions)} transactions.")
    return df_customers, df_transactions


if __name__ == "__main__":
    customers, txs = generate_synthetic_data()
    print(customers.head())
    print(txs.head())
