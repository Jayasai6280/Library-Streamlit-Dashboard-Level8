
import json
import logging
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=BASE_DIR / "dashboard_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def load_config():
    config_path = BASE_DIR / "config.json"

    if not config_path.exists():
        raise FileNotFoundError("config.json was not found.")

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    required_keys = [
        "data_file", "page_title", "page_icon",
        "date_column", "category_column",
        "sales_column", "quantity_column"
    ]

    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing configuration setting: {key}")

    return config


def load_sales_data(config):
    data_path = BASE_DIR / config["data_file"]

    if not data_path.exists():
        raise FileNotFoundError("Sales dataset was not found.")

    data = pd.read_csv(data_path)

    if data.empty:
        raise ValueError("Sales dataset is empty.")

    required_columns = [
        config["date_column"],
        config["category_column"],
        config["sales_column"],
        config["quantity_column"]
    ]

    if not all(column in data.columns for column in required_columns):
        raise ValueError("Dataset is missing required columns.")

    if data[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    data[config["date_column"]] = pd.to_datetime(
        data[config["date_column"]], errors="raise"
    )

    for column in [
        config["sales_column"],
        config["quantity_column"]
    ]:
        data[column] = pd.to_numeric(data[column], errors="raise")

        if (data[column] < 0).any():
            raise ValueError(f"Negative values found in {column}.")

    return data


def main():
    st.set_page_config(
        page_title="Library Sales Dashboard",
        page_icon="📚",
        layout="wide"
    )

    try:
        config = load_config()
        data = load_sales_data(config)

        st.title("📚 " + config["page_title"])
        st.write("Interactive historical sales analysis for the Library Management System.")

        date_col = config["date_column"]
        category_col = config["category_column"]
        sales_col = config["sales_column"]
        quantity_col = config["quantity_column"]

        st.sidebar.header("Dashboard Filters")

        categories = sorted(data[category_col].unique().tolist())
        selected_categories = st.sidebar.multiselect(
            "Select Book Categories",
            categories,
            default=categories
        )

        start_date = st.sidebar.date_input(
            "Start Date",
            value=data[date_col].min().date()
        )

        end_date = st.sidebar.date_input(
            "End Date",
            value=data[date_col].max().date()
        )

        if start_date > end_date:
            st.error("Start date cannot be after end date.")
            return

        filtered = data[
            (data[category_col].isin(selected_categories))
            & (data[date_col].dt.date >= start_date)
            & (data[date_col].dt.date <= end_date)
        ]

        if filtered.empty:
            st.warning("No sales records match the selected filters.")
            return

        total_revenue = filtered[sales_col].sum()
        total_books = filtered[quantity_col].sum()
        total_records = len(filtered)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
        col2.metric("Books Sold", f"{total_books:,.0f}")
        col3.metric("Sales Records", total_records)

        st.subheader("Historical Sales Trend")

        monthly = (
            filtered.groupby(
                [pd.Grouper(key=date_col, freq="MS"), category_col]
            )[sales_col]
            .sum()
            .reset_index()
        )

        chart_type = st.selectbox(
            "Choose Chart Type",
            ["Line Chart", "Bar Chart"]
        )

        if chart_type == "Line Chart":
            fig = px.line(
                monthly,
                x=date_col,
                y=sales_col,
                color=category_col,
                markers=True,
                title="Monthly Revenue by Book Category"
            )
        else:
            fig = px.bar(
                monthly,
                x=date_col,
                y=sales_col,
                color=category_col,
                barmode="group",
                title="Monthly Revenue by Book Category"
            )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Books Sold by Category")

        category_sales = (
            filtered.groupby(category_col)[quantity_col]
            .sum()
            .reset_index()
        )

        pie_fig = px.pie(
            category_sales,
            names=category_col,
            values=quantity_col,
            title="Book Sales Distribution"
        )

        st.plotly_chart(pie_fig, use_container_width=True)

        st.subheader("Sales Data")
        st.dataframe(filtered, use_container_width=True)

        st.success("Library Sales Dashboard loaded successfully!")

    except Exception as error:
        logging.exception("Dashboard failed: %s", error)
        st.error(f"Unable to load dashboard: {error}")


if __name__ == "__main__":
    main()
