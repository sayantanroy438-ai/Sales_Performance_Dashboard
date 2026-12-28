import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from google import genai

# LOAD ENVIRONMENT VARIABLES
load_dotenv()

# GEMINI API CONFIGURATION
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    st.error(
        "Gemini API key not found. "
        "Please check your .env file."
    )
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

# LOAD DATASET
@st.cache_data
def load_data():

    file_path = Path(__file__).parent / "sales_data.csv"

    df = pd.read_csv(
        file_path,
        encoding="latin1"
    )

    # Convert Order Date to datetime
    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        format="mixed",
        errors="coerce"
    )

    return df

df = load_data()

# HEADER
st.title(
    "📊 Sales Performance & Business Insights Dashboard"
)

st.write(
    "A decision-support dashboard for Sales Managers "
    "to monitor sales performance, profitability, "
    "and business trends."
)

# SIDEBAR FILTERS
st.sidebar.header("🎛️ Dashboard Filters")

# RESET ALL FILTERS BUTTON
def clear_all_filters():
    for key in [
        "filter_dates",
        "filter_regions",
        "filter_categories",
        "filter_sub_categories",
        "filter_segments"
    ]:
        if key in st.session_state:
            del st.session_state[key]

st.sidebar.button(
    "🧹 Clear All Filters",
    on_click=clear_all_filters,
    use_container_width=True
)

# DATE FILTER
min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

selected_dates = st.sidebar.date_input(
    "📅 Order Date",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="filter_dates"
)

# REGION FILTER
regions = sorted(
    df["Region"].dropna().unique()
)

selected_regions = st.sidebar.multiselect(
    "🌎 Region",
    options=regions,
    default=regions,
    key="filter_regions"
)

# CATEGORY FILTER
categories = sorted(
    df["Category"].dropna().unique()
)

selected_categories = st.sidebar.multiselect(
    "🏷️ Category",
    options=categories,
    default=categories,
    key="filter_categories"
)

# SUB-CATEGORY FILTER
sub_categories = sorted(
    df["Sub-Category"].dropna().unique()
)

selected_sub_categories = st.sidebar.multiselect(
    "📦 Sub-Category",
    options=sub_categories,
    default=sub_categories,
    key="filter_sub_categories"
)

# CUSTOMER SEGMENT FILTER
segments = sorted(
    df["Segment"].dropna().unique()
)

selected_segments = st.sidebar.multiselect(
    "👥 Customer Segment",
    options=segments,
    default=segments,
    key="filter_segments"
)

# APPLY FILTERS
filtered_df = df.copy()

# DATE FILTER
if len(selected_dates) == 2:

    start_date = pd.to_datetime(
        selected_dates[0]
    )

    end_date = pd.to_datetime(
        selected_dates[1]
    )

    filtered_df = filtered_df[
        (filtered_df["Order Date"] >= start_date)
        & (filtered_df["Order Date"] <= end_date)
    ]

# REGION FILTER
if selected_regions:

    filtered_df = filtered_df[
        filtered_df["Region"].isin(
            selected_regions
        )
    ]

# CATEGORY FILTER
if selected_categories:

    filtered_df = filtered_df[
        filtered_df["Category"].isin(
            selected_categories
        )
    ]

# SUB-CATEGORY FILTER
if selected_sub_categories:

    filtered_df = filtered_df[
        filtered_df["Sub-Category"].isin(
            selected_sub_categories
        )
    ]

# CUSTOMER SEGMENT FILTER
if selected_segments:

    filtered_df = filtered_df[
        filtered_df["Segment"].isin(
            selected_segments
        )
    ]

# EXECUTIVE KPI CALCULATIONS
total_sales = filtered_df["Sales"].sum()

total_profit = filtered_df["Profit"].sum()

total_orders = filtered_df["Order ID"].nunique()

average_order_value = (
    total_sales / total_orders
    if total_orders > 0
    else 0
)

# EXECUTIVE OVERVIEW
st.subheader("📌 Executive Overview")

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        label="💰 Total Sales",
        value=f"${total_sales:,.2f}"
    )


with col2:

    st.metric(
        label="📈 Total Profit",
        value=f"${total_profit:,.2f}"
    )


with col3:

    st.metric(
        label="📦 Total Orders",
        value=f"{total_orders:,}"
    )


with col4:

    st.metric(
        label="🛒 Average Order Value",
        value=f"${average_order_value:,.2f}"
    )

# FILTERED DATA SUMMARY
st.caption(
    f"Showing {len(filtered_df):,} sales records "
    "based on the selected filters."
)

# MONTHLY SALES & PROFIT TREND
st.subheader("📈 Monthly Sales & Profit Trend")


monthly_data = filtered_df.copy()


# Create Month column
monthly_data["Month"] = (
    monthly_data["Order Date"]
    .dt.to_period("M")
    .astype(str)
)


# Aggregate Sales and Profit by Month
monthly_summary = (
    monthly_data
    .groupby("Month", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
)


# Create line chart
monthly_fig = px.line(
    monthly_summary,
    x="Month",
    y=["Sales", "Profit"],
    markers=True,
    title="Monthly Sales and Profit Performance"
)


# Improve chart layout
monthly_fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Amount ($)",
    legend_title="Metric",
    hovermode="x unified"
)


# Display chart
st.plotly_chart(
    monthly_fig,
    use_container_width=True
)

# CATEGORY PERFORMANCE
st.subheader("🏷️ Category Performance")


# Aggregate Sales and Profit by Category
category_summary = (
    filtered_df
    .groupby("Category", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
)


# Convert data into long format
category_chart_data = category_summary.melt(
    id_vars="Category",
    value_vars=["Sales", "Profit"],
    var_name="Metric",
    value_name="Amount"
)


# Create grouped bar chart
category_fig = px.bar(
    category_chart_data,
    x="Category",
    y="Amount",
    color="Metric",
    barmode="group",
    text_auto=".2s",
    title="Sales vs Profit by Category"
)


# Improve chart layout
category_fig.update_layout(
    xaxis_title="Category",
    yaxis_title="Amount ($)",
    legend_title="Metric",
    hovermode="x unified"
)


# Display chart
st.plotly_chart(
    category_fig,
    use_container_width=True
)

# REGIONAL PERFORMANCE
st.subheader("🌎 Regional Performance")


# Aggregate Sales and Profit by Region
region_summary = (
    filtered_df
    .groupby("Region", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
)


# Convert data into long format
region_chart_data = region_summary.melt(
    id_vars="Region",
    value_vars=["Sales", "Profit"],
    var_name="Metric",
    value_name="Amount"
)


# Create grouped bar chart
region_fig = px.bar(
    region_chart_data,
    x="Region",
    y="Amount",
    color="Metric",
    barmode="group",
    text_auto=".2s",
    title="Sales vs Profit by Region"
)


# Improve chart layout
region_fig.update_layout(
    xaxis_title="Region",
    yaxis_title="Amount ($)",
    legend_title="Metric",
    hovermode="x unified"
)


# Display chart
st.plotly_chart(
    region_fig,
    use_container_width=True
)

# PROFITABILITY PROBLEM AREAS
st.subheader("⚠️ Profitability Problem Areas")

st.write(
    "Sub-categories with high sales but relatively low "
    "or negative profit may require management attention."
)

# SUB-CATEGORY PERFORMANCE
profitability_summary = (
    filtered_df
    .groupby("Sub-Category", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
)


# Calculate Profit Margin
profitability_summary["Profit Margin (%)"] = (
    profitability_summary["Profit"]
    / profitability_summary["Sales"]
    * 100
)


# Sort by Profit
profitability_summary = profitability_summary.sort_values(
    by="Profit"
)

# DISPLAY PERFORMANCE TABLE
st.dataframe(
    profitability_summary.style.format(
        {
            "Sales": "${:,.2f}",
            "Profit": "${:,.2f}",
            "Profit Margin (%)": "{:.2f}%"
        }
    ),
    use_container_width=True
)

# LOSS-MAKING SUB-CATEGORIES
loss_making = profitability_summary[
    profitability_summary["Profit"] < 0
].sort_values(
    by="Profit"
)


if not loss_making.empty:

    st.warning(
        f"⚠️ {len(loss_making)} sub-category(s) "
        "are currently showing negative profit."
    )

    st.write(
        "These areas may require further investigation "
        "of pricing, discounts, costs, or product strategy."
    )

else:

    st.success(
        "✅ No sub-categories are showing negative profit "
        "for the selected filters."
    )

# PROFITABILITY BAR CHART
profitability_fig = px.bar(
    profitability_summary,
    x="Sub-Category",
    y="Profit",
    title="Profit by Sub-Category",
    text_auto=".2s"
)


profitability_fig.update_layout(
    xaxis_title="Sub-Category",
    yaxis_title="Profit ($)",
    hovermode="x unified"
)


st.plotly_chart(
    profitability_fig,
    use_container_width=True
)

# AI BUSINESS INSIGHTS
st.subheader("🤖 AI Business Insights")

st.write(
    "Generate AI-powered insights and recommendations "
    "based on the selected sales data."
)

# PREPARE BUSINESS SUMMARY FOR GEMINI
if st.button("✨ Generate AI Business Insights"):

    # Top categories by sales
    top_categories = (
        category_summary
        .sort_values("Sales", ascending=False)
        .head(3)
    )

    # Top regions by sales
    top_regions = (
        region_summary
        .sort_values("Sales", ascending=False)
        .head(3)
    )

    # Lowest profit sub-categories
    problem_areas = (
        profitability_summary
        .sort_values("Profit")
        .head(5)
    )

    business_summary = f"""
You are a business analyst helping a Sales Manager.

Analyze the following sales performance summary.

Overall Performance:
- Total Sales: ${total_sales:,.2f}
- Total Profit: ${total_profit:,.2f}
- Total Orders: {total_orders:,}
- Average Order Value: ${average_order_value:,.2f}

Top Categories by Sales:
{top_categories.to_string(index=False)}

Top Regions by Sales:
{top_regions.to_string(index=False)}

Sub-Categories with Lowest Profit:
{problem_areas.to_string(index=False)}

Provide a concise business analysis with exactly these sections:

1. Key Findings
2. Areas Requiring Attention
3. Business Recommendations

Focus only on the information provided.
Do not invent numbers or facts.
Keep the recommendations practical for a Sales Manager.
"""


    
    # CALL GEMINI
    with st.spinner("🤖 Analyzing business performance..."):
    
            try:
    
                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=business_summary
                )
    
                st.markdown("### 💡 AI-Generated Business Insights")
    
                st.markdown(
                    response.text
                )
    
            except Exception as e:
    
                st.error(
                    f"Unable to generate AI insights: {e}"
                )


# ASK YOUR BUSINESS DATA
st.subheader("💬 Ask Your Business Data")

st.write(
    "Ask a business-related question about the selected "
    "sales data and get an AI-powered answer."
)



# BUSINESS QUESTION INPUT
user_question = st.text_input(
    "💭 Enter your business question",
    placeholder="Example: Which region should management focus on?"
)

# ASK GEMINI BUTTON
if st.button("🤖 Ask Gemini"):

    if not user_question.strip():

        st.warning(
            "Please enter a business question first."
        )

    else:

        # Prepare data summaries
        category_data = (
            filtered_df
            .groupby("Category", as_index=False)
            .agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum")
            )
            .sort_values(
                "Sales",
                ascending=False
            )
        )

        region_data = (
            filtered_df
            .groupby("Region", as_index=False)
            .agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum")
            )
            .sort_values(
                "Sales",
                ascending=False
            )
        )

        subcategory_data = (
            filtered_df
            .groupby("Sub-Category", as_index=False)
            .agg(
                Sales=("Sales", "sum"),
                Profit=("Profit", "sum")
            )
            .sort_values(
                "Profit"
            )
        )

        segment_data = (
    filtered_df
    .groupby("Segment", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
    .sort_values(
        "Profit",
        ascending=False
    )
)
        
        # BUSINESS DATA SUMMARY
        

        question_context = f"""
You are an AI business analyst helping a Sales Manager.

Answer the user's business question using ONLY the
provided sales analysis data.

USER QUESTION:
{user_question}

OVERALL PERFORMANCE:
- Total Sales: ${total_sales:,.2f}
- Total Profit: ${total_profit:,.2f}
- Total Orders: {total_orders:,}
- Average Order Value: ${average_order_value:,.2f}

CATEGORY PERFORMANCE:
{category_data.to_string(index=False)}

REGIONAL PERFORMANCE:
{region_data.to_string(index=False)}

SUB-CATEGORY PERFORMANCE:
{subcategory_data.to_string(index=False)}

CUSTOMER SEGMENT PERFORMANCE:
{segment_data.to_string(index=False)}

Instructions:
- Give a clear and concise business answer.
- Use numbers from the provided data when useful.
- Do not invent facts or numbers.
- If the question cannot be answered from the provided
  data, clearly say that the available data is insufficient.
- Keep the answer relevant to a Sales Manager.
"""
        
        # GEMINI RESPONSE
        with st.spinner(
                    "🤖 Analyzing your business question..."
                ):
        
                    try:
        
                        response = client.models.generate_content(
                            model="gemini-3.5-flash",
                            contents=question_context
                        )
        
                        st.markdown("### 💡 Gemini's Answer")
        
                        st.markdown(
                            response.text
                        )
        
                    except Exception as e:
        
                        st.error(
                            f"Unable to generate answer: {e}"
                        )

# FOOTER
st.divider()

st.caption(
    "Sales Performance & Business Insights Dashboard • "
    "Built with Python, Pandas, Plotly, Streamlit and Gemini AI"
)
