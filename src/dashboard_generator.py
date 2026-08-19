"""
Executive Dashboard Generator
Renders a modern, interactive, standalone HTML executive dashboard using Plotly
with rich visual design, KPI cards, retention heatmaps, and RFM breakdowns.
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path

class DashboardGenerator:
    def __init__(self, kpi_dict: dict, monthly_df: pd.DataFrame, cohort_pct_df: pd.DataFrame, rfm_summary_df: pd.DataFrame, channel_df: pd.DataFrame):
        self.kpis = kpi_dict
        self.monthly_df = monthly_df
        self.cohort_pct_df = cohort_pct_df
        self.rfm_summary_df = rfm_summary_df
        self.channel_df = channel_df

    def _generate_monthly_revenue_chart_html(self) -> str:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=self.monthly_df["year_month"],
            y=self.monthly_df["monthly_revenue"],
            name="Net Revenue ($)",
            marker_color="#3b82f6",
            opacity=0.85
        ))
        fig.add_trace(go.Scatter(
            x=self.monthly_df["year_month"],
            y=self.monthly_df["mom_growth_pct"],
            name="MoM Growth (%)",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#10b981", width=3),
            marker=dict(size=7)
        ))
        fig.update_layout(
            title="Monthly Revenue Trend & Month-over-Month Growth Rate",
            template="plotly_white",
            xaxis_title="Billing Month",
            yaxis=dict(title="Net Revenue ($)", tickprefix="$"),
            yaxis2=dict(title="MoM Growth (%)", overlaying="y", side="right", ticksuffix="%"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=40, r=40, t=50, b=40),
            height=380
        )
        return fig.to_html(full_html=False, include_plotlyjs=False)

    def _generate_cohort_heatmap_html(self) -> str:
        z_vals = self.cohort_pct_df.values
        x_labels = [f"M+{c}" for c in self.cohort_pct_df.columns]
        y_labels = list(self.cohort_pct_df.index)

        fig = go.Figure(data=go.Heatmap(
            z=z_vals,
            x=x_labels,
            y=y_labels,
            colorscale="Blues",
            colorbar=dict(title="Retention %"),
            text=[[f"{val:.1f}%" if pd.notnull(val) else "" for val in row] for row in z_vals],
            texttemplate="%{text}",
            textfont={"size": 10},
            hoverongaps=False
        ))
        fig.update_layout(
            title="Monthly Cohort Retention Heatmap (%)",
            template="plotly_white",
            xaxis_title="Months Since First Acquisition",
            yaxis_title="Cohort Month",
            margin=dict(l=40, r=40, t=50, b=40),
            height=420
        )
        return fig.to_html(full_html=False, include_plotlyjs=False)

    def _generate_rfm_segments_chart_html(self) -> str:
        fig = px.treemap(
            self.rfm_summary_df,
            path=["segment"],
            values="total_revenue",
            color="avg_monetary",
            color_continuous_scale="Viridis",
            title="Customer Segments by Total Revenue Contribution (Size = Revenue, Color = Avg Spend)"
        )
        fig.update_layout(
            margin=dict(l=20, r=20, t=50, b=20),
            height=380
        )
        return fig.to_html(full_html=False, include_plotlyjs=False)

    def _generate_channel_efficiency_chart_html(self) -> str:
        fig = px.scatter(
            self.channel_df,
            x="avg_cac",
            y="avg_ltv",
            size="total_customers",
            color="acquisition_channel",
            hover_name="acquisition_channel",
            text="acquisition_channel",
            title="Acquisition Channel ROI (X = CAC, Y = LTV, Bubble Size = Volume)",
            labels={"avg_cac": "Avg Customer Acquisition Cost ($)", "avg_ltv": "Avg Customer Lifetime Value ($)"}
        )
        fig.update_traces(textposition="top center")
        fig.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=380,
            showlegend=False
        )
        return fig.to_html(full_html=False, include_plotlyjs=False)

    def render_to_file(self, output_filepath: Path):
        rev_chart = self._generate_monthly_revenue_chart_html()
        cohort_chart = self._generate_cohort_heatmap_html()
        rfm_chart = self._generate_rfm_segments_chart_html()
        channel_chart = self._generate_channel_efficiency_chart_html()

        # Build KPI Cards HTML
        kpi_cards_html = ""
        top_kpis = [
            ("Total Net Revenue", self.kpis["Total Revenue (Net)"], "Lifetime processed volume"),
            ("Average Order Value (AOV)", self.kpis["Average Order Value (AOV)"], "Per completed checkout"),
            ("Customer LTV", self.kpis["Customer Lifetime Value (LTV)"], "Average value per paying user"),
            ("Blended CAC", self.kpis["Blended CAC"], "Average cost to acquire"),
            ("LTV : CAC Ratio", self.kpis["LTV / CAC Ratio"], "Target benchmark > 3.0x"),
            ("Customer Churn Rate", self.kpis["Customer Churn Rate"], ">90-day inactivity benchmark")
        ]

        for title, val, sub in top_kpis:
            kpi_cards_html += f"""
            <div class="kpi-card">
                <div class="kpi-label">{title}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """

        # Build Segment Table HTML
        seg_rows_html = ""
        for _, row in self.rfm_summary_df.iterrows():
            seg_rows_html += f"""
            <tr>
                <td><strong>{row['segment']}</strong></td>
                <td>{row['customer_count']:,} ({row['customer_share_pct']}%)</td>
                <td>${row['total_revenue']:,.2f} ({row['revenue_share_pct']}%)</td>
                <td>${row['avg_monetary']:,.2f}</td>
                <td>{row['avg_frequency']} orders</td>
                <td>{row['avg_recency']} days</td>
            </tr>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Executive Growth & Customer Analytics Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-main: #f8fafc;
            --card-bg: #ffffff;
            --text-primary: #0f172a;
            --text-secondary: #64748b;
            --accent-primary: #3b82f6;
            --accent-success: #10b981;
            --border-color: #e2e8f0;
            --shadow-sm: 0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
            --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.08), 0 2px 4px -1px rgba(0,0,0,0.04);
        }}
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        body {{
            background-color: var(--bg-main);
            color: var(--text-primary);
            padding: 2rem 3rem;
            line-height: 1.5;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2rem;
            padding-bottom: 1.5rem;
            border-bottom: 1px solid var(--border-color);
        }}
        .header h1 {{
            font-size: 1.85rem;
            font-weight: 800;
            color: var(--text-primary);
            letter-spacing: -0.02em;
        }}
        .header .badge {{
            background-color: #eff6ff;
            color: var(--accent-primary);
            padding: 0.4rem 0.8rem;
            border-radius: 9999px;
            font-weight: 600;
            font-size: 0.85rem;
            border: 1px solid #bfdbfe;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 1.25rem;
            margin-bottom: 2rem;
        }}
        .kpi-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            border: 1px solid var(--border-color);
            box-shadow: var(--shadow-sm);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: var(--shadow-md);
        }}
        .kpi-label {{
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.4rem;
        }}
        .kpi-value {{
            font-size: 1.75rem;
            font-weight: 800;
            color: var(--text-primary);
            margin-bottom: 0.25rem;
        }}
        .kpi-sub {{
            font-size: 0.8rem;
            color: var(--text-secondary);
        }}
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1.5rem;
            margin-bottom: 2rem;
        }}
        .chart-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.25rem;
            border: 1px solid var(--border-color);
            box-shadow: var(--shadow-sm);
        }}
        .full-width {{
            grid-column: span 2;
        }}
        .table-container {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.5rem;
            border: 1px solid var(--border-color);
            box-shadow: var(--shadow-sm);
            margin-bottom: 2rem;
            overflow-x: auto;
        }}
        .table-container h2 {{
            font-size: 1.25rem;
            font-weight: 700;
            margin-bottom: 1rem;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.92rem;
        }}
        th, td {{
            text-align: left;
            padding: 0.75rem 1rem;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            background: #f1f5f9;
            color: var(--text-secondary);
            font-weight: 600;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        tr:hover td {{
            background-color: #f8fafc;
        }}
        .footer {{
            text-align: center;
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-top: 2rem;
            padding-top: 1rem;
            border-top: 1px solid var(--border-color);
        }}
        @media (max-width: 1024px) {{
            .charts-grid {{
                grid-template-columns: 1fr;
            }}
            .full-width {{
                grid-column: span 1;
            }}
            body {{
                padding: 1.25rem;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1>Executive Customer Analytics & Growth Platform</h1>
            <p style="color: var(--text-secondary); margin-top: 0.25rem;">Comprehensive LTV, Cohort Retention, and RFM Segmentation Analysis</p>
        </div>
        <div class="badge">Production Analytics Pipeline</div>
    </div>

    <!-- KPI Metric Cards -->
    <div class="kpi-grid">
        {kpi_cards_html}
    </div>

    <!-- Analytics Charts -->
    <div class="charts-grid">
        <div class="chart-card">
            {rev_chart}
        </div>
        <div class="chart-card">
            {channel_chart}
        </div>
        <div class="chart-card full-width">
            {cohort_chart}
        </div>
        <div class="chart-card full-width">
            {rfm_chart}
        </div>
    </div>

    <!-- RFM Segmentation Breakdown Table -->
    <div class="table-container">
        <h2>Customer RFM Segmentation & Behavioral Contribution</h2>
        <table>
            <thead>
                <tr>
                    <th>Customer Segment</th>
                    <th>Customer Count (Share)</th>
                    <th>Total Revenue (Share)</th>
                    <th>Average Spend (M)</th>
                    <th>Avg Order Frequency (F)</th>
                    <th>Avg Days Since Purchase (R)</th>
                </tr>
            </thead>
            <tbody>
                {seg_rows_html}
            </tbody>
        </table>
    </div>

    <div class="footer">
        Customer Analytics & Growth Platform &bull; Built with Python, Pandas, & Plotly
    </div>
</body>
</html>"""

        output_filepath.write_text(html_content, encoding="utf-8")
        
        # Also sync to deployment targets for Vercel, Netlify, and GitHub Pages
        base_dir = output_filepath.parent.parent
        targets = [
            base_dir / "index.html",
            base_dir / "public" / "index.html",
            base_dir / "docs" / "index.html"
        ]
        for target in targets:
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(html_content, encoding="utf-8")
            except Exception:
                pass

        print(f"[Dashboard] Executive HTML Dashboard successfully rendered to {output_filepath}")
