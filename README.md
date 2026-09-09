# 📊 Sales Performance & Business Insights Dashboard

A business-friendly Streamlit application designed to help Sales Managers and Business Managers monitor sales performance, profitability, trends, and regional and category-level performance.

The application combines **Python, Pandas, Plotly, Streamlit, and Gemini AI** to turn sales data into interactive business insights and recommendations.

---

## 🎯 Business Problem

Businesses often have large amounts of sales data but may find it difficult to quickly identify important performance trends and problem areas.

This application helps answer questions such as:

- How are overall sales and profit performing?
- How are sales and profit changing over time?
- Which product categories generate the most sales?
- Which regions perform the best?
- Which sub-categories have weak or negative profitability?
- What business areas require management attention?
- What recommendations can be made based on the available sales data?

---

## 👤 Target Users

The primary users of this application are:

- Sales Managers
- Business Managers
- Business Analysts
- Sales Operations Teams

The dashboard is designed to provide quick and easy-to-understand information for business decision-making.

---

## 🚀 Key Features

### 📌 Executive Overview

Displays important KPIs based on the selected filters:

- Total Sales
- Total Profit
- Total Orders
- Average Order Value

### 🎛️ Interactive Filters

Users can filter the dashboard by:

- Order Date
- Region
- Category
- Sub-Category
- Customer Segment

All dashboard calculations and visualizations update according to the selected filters.

### 📈 Sales & Profit Trend

An interactive monthly chart helps users understand how sales and profit change over time.

### 🏷️ Category Performance

Compares sales and profit across different product categories.

### 🌎 Regional Performance

Compares sales and profit across different regions to identify strong and weak markets.

### ⚠️ Profitability Problem Areas

Analyzes sub-category-level performance using:

- Sales
- Profit
- Profit Margin

The dashboard also highlights sub-categories with negative profit.

### 🤖 AI Business Insights

Uses Gemini AI to analyze summarized business performance data and generate:

- Key Findings
- Areas Requiring Attention
- Business Recommendations

### 💬 Ask Your Business Data

Users can ask business-related questions about the selected data and receive AI-powered answers from Gemini.

Example questions:

- Which region has the highest sales?
- Which region has the highest profit?
- Which sub-categories are loss-making?
- Which category is performing best?
- What should management focus on?

---

## 🛠️ Technology Stack

- **Python**
- **Streamlit**
- **Pandas**
- **Plotly**
- **Google Gemini API**
- **python-dotenv**

---

## 📂 Project Structure

```text
Sales_Performance_Dashboard/
│
├── sales_dashboard_app.py
├── sales_data.csv
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
