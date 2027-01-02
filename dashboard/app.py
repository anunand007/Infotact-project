import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="FinOpsFlow Dashboard",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ FinOpsFlow")
st.subheader("Cloud Cost Intelligence & Unit Economics Engine")

# Load the local CSV
data_path = (
    Path(__file__).resolve().parent.parent
    / "data" / "processed"
    / "focus_cleaned_intermediate.csv"
)

if not data_path.exists():
    st.error(f"Dataset not found: {data_path}")
    st.stop()

df = pd.read_csv(data_path)

cost_cols = [
    "BilledCost", "EffectiveCost",
    "ContractedCost", "ListCost"
]
required = cost_cols + [
    "ProviderName", "ServiceName", "RegionName",
    "BillingCurrency", "ChargePeriodStart"
]

missing = [col for col in required if col not in df.columns]
if missing:
    st.error(f"Missing dataset columns: {', '.join(missing)}")
    st.stop()

for col in cost_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["ChargePeriodStart"] = pd.to_datetime(
    df["ChargePeriodStart"], errors="coerce", utc=True
)

for col in ["ProviderName", "ServiceName", "RegionName"]:
    df[col] = df[col].fillna("Unknown").astype(str)

# Keep different currencies separate
currencies = sorted(df["BillingCurrency"].dropna().unique())
if not currencies:
    st.error("No billing currency found in the dataset.")
    st.stop()

st.sidebar.header("Dashboard Filters")
currency = st.sidebar.selectbox("Billing currency", currencies)

filtered = df[df["BillingCurrency"] == currency].copy()

for col, label in [
    ("ProviderName", "Cloud provider"),
    ("ServiceName", "Service"),
    ("RegionName", "Region")
]:
    selected = st.sidebar.multiselect(
        label, sorted(filtered[col].unique()),
        placeholder="All"
    )
    if selected:
        filtered = filtered[filtered[col].isin(selected)]

if filtered.empty:
    st.warning("No records match your filters.")
    st.stop()

# 1. Cost overview
st.header("1. Cloud Cost Overview")
cards = st.columns(4)

for card, col, label in zip(cards, cost_cols, [
    "Billed Cost", "Effective Cost",
    "Contracted Cost", "List Cost"
]):
    total = filtered[col].sum(min_count=1)
    value = f"{currency} {total:,.2f}" if pd.notna(total) else "N/A"
    card.metric(label, value)

a, b, c = st.columns(3)
a.metric("Cloud Providers", filtered["ProviderName"].nunique())
b.metric("Services", filtered["ServiceName"].nunique())
c.metric("Billing Records", f"{len(filtered):,}")

st.divider()

# Shared chart settings
def show_chart(fig):
    fig.update_layout(
        template="plotly_white",
        font=dict(size=16, color="#172033"),
        margin=dict(l=20, r=20, t=30, b=30)
    )
    st.plotly_chart(fig, use_container_width=True)

# 2. Provider comparison
st.header("2. Cloud Provider Comparison")
provider = filtered.groupby("ProviderName")[cost_cols].sum(
    min_count=1
).reset_index()

show_chart(px.bar(
    provider, x="ProviderName", y=cost_cols,
    barmode="group",
    labels={"value": f"Cost ({currency})", "variable": "Cost type"}
))

# 3. Service and region spending
st.header("3. Spending by Service and Region")

for col, label in [
    ("ServiceName", "Service"),
    ("RegionName", "Region")
]:
    top = (
        filtered.groupby(col)["BilledCost"]
        .sum(min_count=1).dropna().nlargest(10).reset_index()
        .sort_values("BilledCost")
    )
    st.subheader(f"Top 10 {label}s by Billed Cost")
    if not top.empty:
        show_chart(px.bar(
            top, x="BilledCost", y=col,
            orientation="h",
            color_discrete_sequence=["#2563eb"],
            labels={"BilledCost": f"Billed cost ({currency})"}
        ))
    else:
        st.info("No billed cost values available.")

# 4. Daily spending
st.header("4. Daily Spending Trend")
daily = filtered.assign(
    Date=filtered["ChargePeriodStart"].dt.date
).groupby("Date")[["BilledCost", "EffectiveCost"]].sum(
    min_count=1
).reset_index()

if not daily.empty:
    show_chart(px.line(
        daily, x="Date", y=["BilledCost", "EffectiveCost"],
        markers=True,
        labels={"value": f"Cost ({currency})", "variable": "Cost type"}
    ))
else:
    st.info("No valid charge dates available.")

# 5. Resource tags and environment
st.header("5. Resource Tagging")

if "Tags" in filtered.columns:
    tags = filtered["Tags"].fillna("").astype(str).str.strip()
    tagged = ~tags.str.lower().isin(["", "{}", "null", "nan"])
    st.metric("Records with tags", f"{tagged.mean() * 100:.1f}%")
    tag_counts = pd.DataFrame({
        "Tag status": ["Tagged", "Untagged"],
        "Records": [int(tagged.sum()), int((~tagged).sum())]
    })
    show_chart(px.pie(
        tag_counts, names="Tag status", values="Records",
        hole=0.5
    ))
else:
    st.info("This dataset has no Tags column.")

# 6. Cost distribution
st.header("6. Billed Cost Distribution")
cost = filtered["BilledCost"]
distribution = pd.DataFrame({
    "Cost type": ["Positive", "Zero", "Negative", "Missing"],
    "Records": [
        int((cost > 0).sum()), int((cost == 0).sum()),
        int((cost < 0).sum()), int(cost.isna().sum())
    ]
})
show_chart(px.pie(
    distribution, names="Cost type", values="Records", hole=0.5
))

# 7. Cost variance
st.header("7. Cost Variance")
paired = filtered[["ListCost", "BilledCost"]].dropna()
if not paired.empty:
    variance = (paired["ListCost"] - paired["BilledCost"]).sum()
    st.metric("List Cost − Billed Cost", f"{currency} {variance:,.2f}")
    st.caption("Calculated only where both costs are present. This is not necessarily savings.")
else:
    st.info("No records contain both list and billed costs.")

# 8. Advanced Cost Intelligence
st.header("8. Advanced Cost Intelligence")
st.info("Anomaly detection, cost forecasting and unit economics.")

# 9. Billing records and export
st.header("9. Billing Records")
st.dataframe(filtered, use_container_width=True)
st.download_button(
    "Download filtered CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="finopsflow_report.csv",
    mime="text/csv"
)